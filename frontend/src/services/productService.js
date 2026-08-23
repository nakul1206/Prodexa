const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/+$/, '');

const handleResponse = async (response) => {
  if (!response.ok) {
    let errorData = null;
    try {
      errorData = await response.json();
    } catch {
      // not json
    }
    const errorMessage = errorData?.error || errorData?.detail || `Request failed with status ${response.status}`;
    throw new Error(errorMessage);
  }
  return response.json();
};

export const productService = {
  async getProducts() {
    const response = await fetch(`${API_BASE_URL}/api/products`);
    const data = await handleResponse(response);
    return Array.isArray(data) ? data : (data.products || []);
  },

  async getProduct(productId) {
    const response = await fetch(`${API_BASE_URL}/api/products/${encodeURIComponent(productId)}`);
    return handleResponse(response);
  },

  async getAttributes(productId) {
    const response = await fetch(`${API_BASE_URL}/api/products/${encodeURIComponent(productId)}/attributes`);
    return handleResponse(response);
  },

  async getEvidence(productId) {
    const response = await fetch(`${API_BASE_URL}/api/products/${encodeURIComponent(productId)}/evidence`);
    return handleResponse(response);
  },

  async getConflicts(productId) {
    const response = await fetch(`${API_BASE_URL}/api/products/${encodeURIComponent(productId)}/conflicts`);
    return handleResponse(response);
  },

  async analyzeProduct(fileInput, onProgress = () => {}) {
    const stages = [
      { id: 1, label: 'Uploading product document', detail: 'Transmitting PDF/CSV to AI ingestion pipeline' },
      { id: 2, label: 'Extracting specifications', detail: 'Parsing technical tables, attributes, and units' },
      { id: 3, label: 'Validating product attributes', detail: 'Cross-checking normalized values and source evidence' },
      { id: 4, label: 'Finalizing product intelligence', detail: 'Synthesizing confidence matrix and database persistence' }
    ];

    let currentStage = 0;
    onProgress(currentStage, stages[currentStage]);
    const progressInterval = setInterval(() => {
      if (currentStage < stages.length - 1) {
        currentStage++;
        onProgress(currentStage, stages[currentStage]);
      }
    }, 600);

    try {
      const file = fileInput instanceof File ? fileInput : (fileInput?.fileObject || fileInput);
      
      const formData = new FormData();
      if (file instanceof File || file instanceof Blob) {
        const filename = file.name || fileInput?.name || fileInput?.fileName || 'document.pdf';
        formData.append('file', file, filename);
      } else {
        throw new Error('Please select a valid PDF or CSV file to analyze.');
      }

      const response = await fetch(`${API_BASE_URL}/api/analyze`, {
        method: 'POST',
        body: formData,
      });

      const analyzeResult = await handleResponse(response);
      
      // Batch CSV result:
      if (analyzeResult.is_batch || Array.isArray(analyzeResult.product_ids)) {
        return {
          is_batch: true,
          processed: analyzeResult.processed,
          failed: analyzeResult.failed,
          product_ids: analyzeResult.product_ids || [],
          errors: analyzeResult.errors || [],
          message: analyzeResult.message,
        };
      }

      // Single PDF flow: fetch the full canonical product from backend
      const productId = analyzeResult.product_id;
      if (!productId) {
        throw new Error(analyzeResult.message || 'Product analysis completed without product ID');
      }
      const fullProduct = await this.getProduct(productId);
      return fullProduct;
    } finally {
      clearInterval(progressInterval);
    }
  },

  async updateAttribute(productId, attrId, updates) {
    const response = await fetch(
      `${API_BASE_URL}/api/products/${encodeURIComponent(productId)}/attributes/${encodeURIComponent(attrId)}`,
      {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(updates),
      }
    );
    return handleResponse(response);
  },

  async resolveConflict(productId, conflictId, resolution) {
    const payload = {
      status: resolution?.status || 'resolved',
      resolved_value: resolution?.resolved_value || resolution?.value,
      chosen_source: typeof resolution?.chosen_source === 'object' 
        ? resolution.chosen_source 
        : (typeof resolution?.source === 'object' ? resolution.source : (resolution?.chosen_source || resolution?.source)),
      value: resolution?.resolved_value || resolution?.value,
      source: resolution?.chosen_source || resolution?.source,
    };

    const response = await fetch(
      `${API_BASE_URL}/api/products/${encodeURIComponent(productId)}/conflicts/${encodeURIComponent(conflictId)}/resolve`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      }
    );
    return handleResponse(response);
  },

  async exportProduct(productId) {
    const response = await fetch(`${API_BASE_URL}/api/products/${encodeURIComponent(productId)}/export`);
    if (!response.ok) {
      throw new Error(`Export failed with status ${response.status}`);
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${productId}_export.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    return true;
  }
};

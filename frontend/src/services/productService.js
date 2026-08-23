import { initialProducts, sampleUploadOptions } from '../data/mockProductData';

const STORAGE_KEY = 'prodexa_products_store_v1';

const loadStore = () => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      return JSON.parse(saved);
    }
  } catch (e) {
    // fallback
  }
  return JSON.parse(JSON.stringify(initialProducts));
};

const saveStore = (products) => {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(products));
  } catch (e) {
    // fallback
  }
};

let productsStore = loadStore();
const delay = (ms = 300) => new Promise((resolve) => setTimeout(resolve, ms));

export const productService = {
  async getProducts() {
    await delay(250);
    return JSON.parse(JSON.stringify(productsStore));
  },

  async getProduct(productId) {
    await delay(200);
    const product = productsStore.find((p) => p.product_id === productId);
    if (!product) {
      throw new Error(`Product not found: ${productId}`);
    }
    return JSON.parse(JSON.stringify(product));
  },

  async analyzeProduct(fileData, onProgress = () => {}) {
    const stages = [
      { id: 1, label: 'Reading product document', detail: 'Parsing text and geometric vector structure' },
      { id: 2, label: 'Extracting specifications', detail: 'Locating technical tables, attributes, and units' },
      { id: 3, label: 'Validating product attributes', detail: 'Cross-checking normalized values and source evidence' },
      { id: 4, label: 'Generating product intelligence', detail: 'Synthesizing confidence matrix and conflict checks' }
    ];

    for (let i = 0; i < stages.length; i++) {
      onProgress(i, stages[i]);
      const waitTime = i === 1 ? 950 : i === 2 ? 850 : 750;
      await delay(waitTime);
    }

    const fileName = fileData?.name || fileData?.fileName || 'HV-200_Datasheet.pdf';
    let matched = productsStore.find((p) => 
      p.file_name.toLowerCase() === fileName.toLowerCase() ||
      fileName.toLowerCase().includes(p.product_id.toLowerCase())
    );

    if (!matched) {
      matched = productsStore.find((p) => p.product_id === 'HV-200') || productsStore[0];
    }
    return JSON.parse(JSON.stringify(matched));
  },

  async updateAttribute(productId, attrId, updates) {
    await delay(150);
    const productIndex = productsStore.findIndex((p) => p.product_id === productId);
    if (productIndex === -1) throw new Error('Product not found');

    const product = productsStore[productIndex];
    const attrIndex = product.attributes.findIndex((a) => a.id === attrId);
    if (attrIndex === -1) throw new Error('Attribute not found');

    product.attributes[attrIndex] = { ...product.attributes[attrIndex], ...updates };
    const hasUnresolvedConflict = product.conflicts && product.conflicts.some((c) => c.status === 'review');
    const hasReviewAttrs = product.attributes.some((a) => a.status === 'review' || a.status === 'conflict');
    product.review_required = Boolean(hasUnresolvedConflict || hasReviewAttrs);

    saveStore(productsStore);
    return JSON.parse(JSON.stringify(product));
  },

  async resolveConflict(productId, conflictId, resolution) {
    await delay(200);
    const productIndex = productsStore.findIndex((p) => p.product_id === productId);
    if (productIndex === -1) throw new Error('Product not found');

    const product = productsStore[productIndex];
    if (product.conflicts) {
      const confIndex = product.conflicts.findIndex((c) => c.id === conflictId);
      if (confIndex !== -1) {
        product.conflicts[confIndex] = {
          ...product.conflicts[confIndex],
          status: 'resolved',
          chosen_source: resolution.source,
          resolved_value: resolution.value
        };
      }
    }
    const hasUnresolvedConflict = product.conflicts && product.conflicts.some((c) => c.status === 'review');
    const hasReviewAttrs = product.attributes.some((a) => a.status === 'review' || a.status === 'conflict');
    product.review_required = Boolean(hasUnresolvedConflict || hasReviewAttrs);

    saveStore(productsStore);
    return JSON.parse(JSON.stringify(product));
  },

  async exportProduct(productId) {
    const product = await this.getProduct(productId);
    const exportData = {
      _generated_by: 'PRODEXA � AI-Powered Industrial Product Intelligence',
      _schema_version: '1.0.0',
      exported_at: new Date().toISOString(),
      product: product
    };
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${product.product_id}_intelligence_export.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    return true;
  },

  getSampleUploads() {
    return sampleUploadOptions;
  },

  resetData() {
    productsStore = JSON.parse(JSON.stringify(initialProducts));
    saveStore(productsStore);
    return productsStore;
  }
};

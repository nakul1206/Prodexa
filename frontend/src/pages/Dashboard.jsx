import React, { useState, useEffect } from 'react';
import ProductHeader from '../components/ProductHeader';
import ScoreCard from '../components/ScoreCard';
import ReviewBanner from '../components/ReviewBanner';
import AttributeTable from '../components/AttributeTable';
import EvidencePanel from '../components/EvidencePanel';
import ConflictAlert from '../components/ConflictAlert';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import { productService } from '../services/productService';
import { ListOrdered } from 'lucide-react';

export default function Dashboard({ productId, onNavigateToProducts }) {
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedAttribute, setSelectedAttribute] = useState(null);

  const fetchProduct = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await productService.getProduct(productId || 'HV-200');
      setProduct(data);
      if (data.attributes && data.attributes.length > 0) {
        setSelectedAttribute(data.attributes[0]);
      }
    } catch (err) {
      console.error('Failed to load product:', err);
      setError(err.message || 'Product could not be loaded');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProduct();
  }, [productId]);

  const handleUpdateAttributeStatus = async (attrId, updates) => {
    try {
      const updatedProduct = await productService.updateAttribute(product.product_id, attrId, updates);
      setProduct(updatedProduct);
      const updatedSelected = updatedProduct.attributes.find((a) => a.id === attrId);
      if (updatedSelected) {
        setSelectedAttribute(updatedSelected);
      }
    } catch (err) {
      console.error('Failed to update attribute:', err);
    }
  };

  const handleResolveConflict = async (conflictId, chosenResolution) => {
    try {
      const updatedProduct = await productService.resolveConflict(product.product_id, conflictId, chosenResolution);
      setProduct(updatedProduct);
    } catch (err) {
      console.error('Failed to resolve conflict:', err);
    }
  };

  if (loading) {
    return <LoadingState message="Loading product intelligence dashboard..." />;
  }

  if (error || !product) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <ErrorState 
          title="Product not found"
          message={`Unable to locate product ID "${productId}".`}
          onRetry={fetchProduct}
        />
      </div>
    );
  }

  const reviewRequired = Boolean(product.review_required);
  const activeConflicts = (product.conflicts || []).filter(c => c.status === 'review');

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Product Header */}
      <ProductHeader
        product={product}
        onBackToProducts={onNavigateToProducts}
      />

      {/* Review Required Banner */}
      <ReviewBanner
        reviewRequired={reviewRequired}
        conflictCount={activeConflicts.length}
      />

      {/* 4 Summary Metric Score Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <ScoreCard
          title="COMPLETENESS"
          value={`${product.completeness_score}%`}
          subtitle="Schema attributes present"
          highlight={product.completeness_score >= 90 ? 'green' : 'amber'}
        />

        <ScoreCard
          title="OVERALL CONFIDENCE"
          value={`${product.overall_confidence}%`}
          subtitle="Model extraction certainty"
          highlight={product.overall_confidence >= 90 ? 'rose' : 'amber'}
        />

        <ScoreCard
          title="ATTRIBUTES"
          value={product.attributes?.length || 0}
          subtitle="Parsed technical specs"
          icon={ListOrdered}
        />

        <ScoreCard
          title="REVIEW REQUIRED"
          value={reviewRequired ? '⚠ Yes' : '✓ No'}
          subtitle={reviewRequired ? 'Conflicts or low confidence' : 'Ready for publication'}
          highlight={reviewRequired ? 'amber' : 'green'}
        />
      </div>

      {/* Structured Attributes Table */}
      <div className="mb-8">
        <AttributeTable
          attributes={product.attributes || []}
          selectedAttributeId={selectedAttribute?.id}
          onSelectAttribute={(attr) => setSelectedAttribute(attr)}
        />
      </div>

      {/* Validation & Conflicts Section */}
      <ConflictAlert
        conflicts={product.conflicts || []}
        onResolveConflict={handleResolveConflict}
      />

      {/* Right-side Slide-over Evidence Panel */}
      {selectedAttribute && (
        <EvidencePanel
          attribute={selectedAttribute}
          onClose={() => setSelectedAttribute(null)}
          onUpdateStatus={handleUpdateAttributeStatus}
        />
      )}
    </main>
  );
}

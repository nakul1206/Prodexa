import React, { useState, useEffect } from 'react';
import { productService } from '../services/productService';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import { Search, Plus, ShieldCheck, AlertTriangle, FileText, ChevronRight } from 'lucide-react';

export default function ProductsPage({ onSelectProduct, onNavigateToUpload }) {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('all');

  const fetchProducts = async () => {
    try {
      setLoading(true);
      setError(null);
      const list = await productService.getProducts();
      setProducts(list);
    } catch (err) {
      console.error('Failed to load products:', err);
      setError(err.message || 'Could not load products');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProducts();
  }, []);

  const categories = ['all', ...new Set(products.map((p) => p.category).filter(Boolean))];

  const filteredProducts = products.filter((p) => {
    const term = searchTerm.toLowerCase();
    const matchesSearch = 
      (p.product_name || '').toLowerCase().includes(term) ||
      (p.product_id || '').toLowerCase().includes(term) ||
      (p.manufacturer || '').toLowerCase().includes(term);
    
    if (!matchesSearch) return false;
    if (categoryFilter === 'all') return true;
    return p.category === categoryFilter;
  });

  if (loading) {
    return <LoadingState message="Loading analyzed product catalog..." />;
  }

  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <ErrorState onRetry={fetchProducts} message={error} />
      </div>
    );
  }

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#F1DDE5] pb-6 mb-6">
        <div>
          <h1 className="text-2xl font-bold text-[#111111] tracking-tight">
            Analyzed Products
          </h1>
          <p className="text-xs sm:text-sm text-gray-500 mt-1">
            Structured industrial product intelligence extracted by PRODEXA
          </p>
        </div>

        <button
          onClick={onNavigateToUpload}
          className="inline-flex items-center gap-2 px-4 py-2 text-xs sm:text-sm font-medium text-white bg-[#E11D72] hover:bg-[#BE185D] rounded-lg shadow-2xs transition-colors cursor-pointer self-start sm:self-auto"
        >
          <Plus className="w-4 h-4" />
          <span>Upload New Product</span>
        </button>
      </div>

      {/* Filter & Search Bar */}
      <div className="bg-white border border-[#F1DDE5] rounded-xl p-3.5 mb-6 flex flex-col sm:flex-row items-center justify-between gap-3 shadow-2xs">
        {/* Search */}
        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search by product name, ID, or maker..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full text-xs pl-9 pr-3 py-2 bg-[#FFF7FA] border border-[#F1DDE5] rounded-md focus:bg-white focus:outline-hidden focus:ring-1 focus:ring-[#E11D72] focus:border-[#E11D72] transition-all text-[#111111]"
          />
        </div>

        {/* Category Tabs / Filter */}
        <div className="flex items-center gap-1 overflow-x-auto w-full sm:w-auto">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setCategoryFilter(cat)}
              className={`text-xs px-3 py-1.5 rounded-md font-medium capitalize whitespace-nowrap transition-colors cursor-pointer ${
                categoryFilter === cat
                  ? 'bg-[#BE185D] text-white'
                  : 'text-gray-600 hover:bg-[#FFF1F6] hover:text-[#BE185D]'
              }`}
            >
              {cat === 'all' ? 'All Categories' : cat}
            </button>
          ))}
        </div>
      </div>

      {/* Products Table */}
      {filteredProducts.length === 0 ? (
        <div className="bg-white border border-[#F1DDE5] rounded-xl p-12 text-center space-y-4 shadow-xs">
          <div className="w-12 h-12 rounded-full bg-[#FFF1F6] text-[#BE185D] flex items-center justify-center mx-auto border border-[#F1DDE5]">
            <FileText className="w-6 h-6" />
          </div>
          <div className="space-y-1">
            <h2 className="text-base font-semibold text-[#111111]">No products yet</h2>
            <p className="text-xs text-gray-500 max-w-sm mx-auto">
              Upload a product document to start generating structured product intelligence.
            </p>
          </div>
          <button
            onClick={onNavigateToUpload}
            className="inline-flex items-center gap-2 px-4 py-2 text-xs font-medium text-white bg-[#E11D72] hover:bg-[#BE185D] rounded-lg transition-colors cursor-pointer"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Upload Product</span>
          </button>
        </div>
      ) : (
        <div className="bg-white border border-[#F1DDE5] rounded-xl shadow-xs overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm border-collapse">
              <thead>
                <tr className="border-b border-[#F1DDE5] bg-[#FFF7FA] text-xs font-semibold text-gray-700">
                  <th className="py-3 px-4">Product</th>
                  <th className="py-3 px-4">Category</th>
                  <th className="py-3 px-4">Completeness</th>
                  <th className="py-3 px-4">Confidence</th>
                  <th className="py-3 px-4">Review Status</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#F1DDE5]/50 font-normal text-[#111111]">
                {filteredProducts.map((p) => {
                  const hasConflict = p.review_required;

                  return (
                    <tr
                      key={p.product_id}
                      onClick={() => onSelectProduct(p.product_id)}
                      className="hover:bg-[#FFF7FA] transition-colors cursor-pointer group"
                    >
                      {/* Product Name & ID */}
                      <td className="py-3.5 px-4">
                        <div className="font-semibold text-[#111111] group-hover:text-[#BE185D] transition-colors">
                          {p.product_name}
                        </div>
                        <div className="text-xs text-gray-500 font-mono flex items-center gap-2 mt-0.5">
                          <span className="font-medium text-[#BE185D] bg-[#FFF1F6] px-1.5 py-0.2 rounded border border-[#F1DDE5]">{p.product_id}</span>
                          <span className="text-gray-300">·</span>
                          <span>{p.manufacturer}</span>
                        </div>
                      </td>

                      {/* Category */}
                      <td className="py-3.5 px-4 text-xs text-gray-600">
                        {p.category}
                      </td>

                      {/* Completeness */}
                      <td className="py-3.5 px-4">
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-xs font-semibold text-gray-900 w-8">
                            {p.completeness_score}%
                          </span>
                          <div className="w-16 h-1.5 bg-[#FFF1F6] border border-[#F1DDE5]/60 rounded-full overflow-hidden">
                            <div
                              className="h-full bg-[#16A34A] rounded-full"
                              style={{ width: `${p.completeness_score}%` }}
                            />
                          </div>
                        </div>
                      </td>

                      {/* Confidence */}
                      <td className="py-3.5 px-4">
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-xs font-semibold text-gray-900 w-8">
                            {p.overall_confidence}%
                          </span>
                          <div className="w-16 h-1.5 bg-[#FFF1F6] border border-[#F1DDE5]/60 rounded-full overflow-hidden">
                            <div
                              className={`h-full rounded-full ${
                                p.overall_confidence >= 90 ? 'bg-[#BE185D]' : 'bg-[#D97706]'
                              }`}
                              style={{ width: `${p.overall_confidence}%` }}
                            />
                          </div>
                        </div>
                      </td>

                      {/* Review Status */}
                      <td className="py-3.5 px-4">
                        {hasConflict ? (
                          <span className="inline-flex items-center gap-1 text-xs font-medium text-amber-900 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded shadow-2xs">
                            <AlertTriangle className="w-3 h-3 text-[#D97706]" />
                            <span>Needs Review</span>
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-xs font-medium text-emerald-900 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded shadow-2xs">
                            <ShieldCheck className="w-3 h-3 text-[#16A34A]" />
                            <span>Verified Clean</span>
                          </span>
                        )}
                      </td>

                      {/* Action Arrow */}
                      <td className="py-3.5 px-4 text-right">
                        <div className="inline-flex items-center gap-1 text-xs font-semibold text-gray-700 group-hover:text-[#BE185D]">
                          <span>View Dashboard</span>
                          <ChevronRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </main>
  );
}

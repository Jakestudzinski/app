import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Plus, Pencil, Trash2, Package, Search, X, Save } from 'lucide-react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { Textarea } from '../../components/ui/textarea';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../../components/ui/select';

export default function AdminProductsPage() {
  const { token } = useAdminAuth();
  const [products, setProducts] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState({
    name: '', dosage: '', category: 'Peptide', singlePrice: '',
    bulkPrice: '', description: '', form: 'Lyophilized', imageUrl: '',
    purchaseType: 'individual', woocommerceSlug: '', trialDataUrl: '',
  });
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchProducts = async () => {
    setLoading(true);
    const res = await fetch(`${API}/api/admin/products`, { headers });
    const data = await res.json();
    setProducts(data.products || []);
    setLoading(false);
  };

  useEffect(() => { fetchProducts(); }, [token]);

  const resetForm = () => {
    setForm({
      name: '', dosage: '', category: 'Peptide', singlePrice: '',
      bulkPrice: '', description: '', form: 'Lyophilized', imageUrl: '',
      purchaseType: 'individual', woocommerceSlug: '', trialDataUrl: '',
    });
    setEditingId(null);
    setShowForm(false);
  };

  const handleSubmit = async () => {
    if (!form.name) return alert('Product name is required');
    const body = {
      ...form,
      singlePrice: form.singlePrice ? parseFloat(form.singlePrice) : null,
      bulkPrice: form.bulkPrice ? parseFloat(form.bulkPrice) : null,
    };

    if (editingId) {
      await fetch(`${API}/api/admin/products/${editingId}`, {
        method: 'PUT', headers, body: JSON.stringify(body),
      });
    } else {
      await fetch(`${API}/api/admin/products`, {
        method: 'POST', headers, body: JSON.stringify(body),
      });
    }
    resetForm();
    fetchProducts();
  };

  const handleEdit = (product) => {
    setForm({
      name: product.name || '',
      dosage: product.dosage || '',
      category: product.category || 'Peptide',
      singlePrice: product.singlePrice?.toString() || '',
      bulkPrice: product.bulkPrice?.toString() || '',
      description: product.description || '',
      form: product.form || 'Lyophilized',
      imageUrl: product.imageUrl || '',
      purchaseType: product.purchaseType || 'individual',
      woocommerceSlug: product.woocommerceSlug || '',
      trialDataUrl: product.trialDataUrl || '',
    });
    setEditingId(product.id);
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this product?')) return;
    await fetch(`${API}/api/admin/products/${id}`, { method: 'DELETE', headers });
    fetchProducts();
  };

  const filtered = products.filter(p =>
    !search || p.name?.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div data-testid="admin-products-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Product Management</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">{products.length} custom products</p>
        </div>
        <Button
          onClick={() => { resetForm(); setShowForm(true); }}
          className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none"
          data-testid="add-product-btn"
        >
          <Plus className="w-4 h-4 mr-2" /> Add Product
        </Button>
      </div>

      {showForm && (
        <div className="bg-[#0A0A0A] border border-white/10 p-6 mb-6" data-testid="product-form">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-white">
              {editingId ? 'Edit Product' : 'New Product'}
            </h2>
            <button onClick={resetForm} className="text-[#A1A1AA] hover:text-white">
              <X className="w-5 h-5" />
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Name *</label>
              <Input value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))}
                className="bg-[#111] border-white/10 rounded-none text-white" data-testid="product-name-input" />
            </div>
            <div>
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Dosage</label>
              <Input value={form.dosage} onChange={e => setForm(f => ({ ...f, dosage: e.target.value }))}
                className="bg-[#111] border-white/10 rounded-none text-white" placeholder="e.g. 10mg" />
            </div>
            <div>
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Category</label>
              <Select value={form.category} onValueChange={v => setForm(f => ({ ...f, category: v }))}>
                <SelectTrigger className="bg-[#111] border-white/10 rounded-none text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-[#111] border-white/10 rounded-none">
                  {['Peptide', 'Blend', 'Copper Peptide', 'Supply'].map(c => (
                    <SelectItem key={c} value={c}>{c}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div>
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Form</label>
              <Select value={form.form} onValueChange={v => setForm(f => ({ ...f, form: v }))}>
                <SelectTrigger className="bg-[#111] border-white/10 rounded-none text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-[#111] border-white/10 rounded-none">
                  {['Lyophilized', 'Liquid', 'Capsule', 'Powder'].map(c => (
                    <SelectItem key={c} value={c}>{c}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div>
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Single Price ($)</label>
              <Input type="number" value={form.singlePrice}
                onChange={e => setForm(f => ({ ...f, singlePrice: e.target.value }))}
                className="bg-[#111] border-white/10 rounded-none text-white" placeholder="40" />
            </div>
            <div>
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Bulk Price ($, per 10)</label>
              <Input type="number" value={form.bulkPrice}
                onChange={e => setForm(f => ({ ...f, bulkPrice: e.target.value }))}
                className="bg-[#111] border-white/10 rounded-none text-white" placeholder="300" />
            </div>
            <div>
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Purchase Type</label>
              <Select value={form.purchaseType} onValueChange={v => setForm(f => ({ ...f, purchaseType: v }))}>
                <SelectTrigger className="bg-[#111] border-white/10 rounded-none text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-[#111] border-white/10 rounded-none">
                  <SelectItem value="individual">Individual + Bulk</SelectItem>
                  <SelectItem value="bulk-only">Bulk Only</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <label className="text-xs text-[#52525B] uppercase mb-1 block">WooCommerce Slug</label>
              <Input value={form.woocommerceSlug}
                onChange={e => setForm(f => ({ ...f, woocommerceSlug: e.target.value }))}
                className="bg-[#111] border-white/10 rounded-none text-white" placeholder="product-slug" />
            </div>
            <div className="md:col-span-2">
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Image URL <span className="text-[#A1A1AA] normal-case">(leave blank to use default vial image with product name overlay)</span></label>
              <div className="flex gap-2">
                <Input value={form.imageUrl}
                  onChange={e => setForm(f => ({ ...f, imageUrl: e.target.value }))}
                  className="bg-[#111] border-white/10 rounded-none text-white flex-1" placeholder="Leave blank for default or enter custom URL..." />
                {form.imageUrl && (
                  <div className="w-10 h-10 bg-[#111] border border-white/10 flex-shrink-0 overflow-hidden">
                    <img src={form.imageUrl} alt="" className="w-full h-full object-cover" />
                  </div>
                )}
              </div>
            </div>
            <div className="md:col-span-2">
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Trial Data URL</label>
              <Input value={form.trialDataUrl}
                onChange={e => setForm(f => ({ ...f, trialDataUrl: e.target.value }))}
                className="bg-[#111] border-white/10 rounded-none text-white"
                placeholder={`https://pubmed.ncbi.nlm.nih.gov/?term=${encodeURIComponent(form.name || 'peptide')}`} />
              <p className="text-[10px] text-[#52525B] mt-1">
                Suggested: https://pubmed.ncbi.nlm.nih.gov/?term={encodeURIComponent(form.name || 'peptide+name')}
              </p>
            </div>
            <div className="md:col-span-2">
              <label className="text-xs text-[#52525B] uppercase mb-1 block">Description</label>
              <Textarea value={form.description}
                onChange={e => setForm(f => ({ ...f, description: e.target.value }))}
                className="bg-[#111] border-white/10 rounded-none text-white min-h-[80px]"
                placeholder="Product description..." />
            </div>
          </div>
          <div className="flex justify-end gap-2 mt-4">
            <Button variant="ghost" onClick={resetForm} className="text-[#A1A1AA] rounded-none">Cancel</Button>
            <Button onClick={handleSubmit} className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none"
              data-testid="save-product-btn">
              <Save className="w-4 h-4 mr-2" /> {editingId ? 'Update' : 'Create'}
            </Button>
          </div>
        </div>
      )}

      <div className="relative mb-6">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#52525B]" />
        <Input placeholder="Search products..." value={search}
          onChange={e => setSearch(e.target.value)}
          className="bg-[#0A0A0A] border-white/10 rounded-none pl-10 text-white h-9" />
      </div>

      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : filtered.length === 0 ? (
        <div className="text-center py-12 bg-[#0A0A0A] border border-white/5">
          <Package className="w-8 h-8 text-[#52525B] mx-auto mb-3" />
          <p className="text-[#A1A1AA] text-sm">No custom products yet</p>
          <p className="text-[#52525B] text-xs mt-1">Click "Add Product" to create one</p>
        </div>
      ) : (
        <div className="space-y-2">
          {filtered.map(product => (
            <div key={product.id}
              className="bg-[#0A0A0A] border border-white/5 p-4 flex items-center gap-4"
              data-testid={`custom-product-${product.id}`}
            >
              <div className="w-12 h-12 bg-[#111] border border-white/10 flex-shrink-0 overflow-hidden flex items-center justify-center relative">
                {product.imageUrl ? (
                  <img src={product.imageUrl} alt={product.name} className="w-full h-full object-cover" />
                ) : (
                  <>
                    <img src="https://customer-assets.emergentagent.com/job_850f5074-77fb-44c1-90f4-4648a2b37c04/artifacts/k4h22mjz_blank%20vial.jpg" alt={product.name} className="w-full h-full object-cover" />
                    <div className="absolute inset-0 flex flex-col items-center justify-center" style={{ paddingTop: '52%' }}>
                      <span className="block text-center font-bold leading-tight" style={{ color: '#1a1a1a', fontSize: '5px', fontFamily: 'Arial, sans-serif', maxWidth: '55%' }}>{product.name}</span>
                      {product.dosage && <span className="block text-center font-bold" style={{ color: '#1a1a1a', fontSize: '4px', fontFamily: 'Arial, sans-serif' }}>{product.dosage}</span>}
                    </div>
                  </>
                )}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold text-white">{product.name}</p>
                <p className="text-xs text-[#52525B]">
                  {product.dosage} | {product.category} | {product.purchaseType === 'bulk-only' ? 'Bulk Only' : 'Individual'}
                  {product.singlePrice && ` | $${product.singlePrice}`}
                  {product.bulkPrice && ` | Bulk $${product.bulkPrice}`}
                </p>
              </div>
              <div className="flex gap-2">
                <Button size="sm" variant="outline" onClick={() => handleEdit(product)}
                  className="border-white/10 text-[#A1A1AA] rounded-none h-8"
                  data-testid={`edit-product-${product.id}`}>
                  <Pencil className="w-3 h-3" />
                </Button>
                <Button size="sm" variant="outline" onClick={() => handleDelete(product.id)}
                  className="border-[#FF3B30]/30 text-[#FF3B30] rounded-none h-8"
                  data-testid={`delete-product-${product.id}`}>
                  <Trash2 className="w-3 h-3" />
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

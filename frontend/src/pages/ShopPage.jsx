import { useState } from 'react';
import { motion } from 'framer-motion';
import { Search, SlidersHorizontal, Grid3X3, LayoutList } from 'lucide-react';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import { ProductCard } from '../components/ProductCard';

// Sample products - will be replaced with real data
const allProducts = [
  {
    id: 1,
    name: 'BPC-157',
    category: 'Peptide',
    description: 'Body Protection Compound-157, a synthetic peptide studied for tissue repair research.',
    price: 45,
    form: 'Lyophilized',
    cas: '137525-51-0'
  },
  {
    id: 2,
    name: 'TB-500',
    category: 'Peptide',
    description: 'Thymosin Beta-4 fragment, researched for wound healing and tissue regeneration studies.',
    price: 55,
    form: 'Lyophilized',
    cas: '77591-33-4'
  },
  {
    id: 3,
    name: 'GHK-Cu',
    category: 'Copper Peptide',
    description: 'Copper tripeptide complex studied for skin health and collagen synthesis research.',
    price: 35,
    form: 'Lyophilized',
    cas: '49557-75-7'
  },
  {
    id: 4,
    name: 'Semaglutide',
    category: 'Peptide',
    description: 'GLP-1 receptor agonist peptide for metabolic and diabetes research applications.',
    price: 120,
    form: 'Lyophilized',
    cas: '910463-68-2'
  },
  {
    id: 5,
    name: 'PT-141',
    category: 'Peptide',
    description: 'Bremelanotide peptide studied for melanocortin receptor research.',
    price: 65,
    form: 'Lyophilized',
    cas: '32780-32-8'
  },
  {
    id: 6,
    name: 'Tirzepatide',
    category: 'Peptide',
    description: 'Dual GIP/GLP-1 receptor agonist for metabolic research applications.',
    price: 150,
    form: 'Lyophilized',
    cas: '2023788-19-2'
  },
  {
    id: 7,
    name: 'CJC-1295',
    category: 'Peptide',
    description: 'Growth hormone releasing hormone analog for GHRH receptor research.',
    price: 75,
    form: 'Lyophilized',
    cas: '863288-34-0'
  },
  {
    id: 8,
    name: 'Ipamorelin',
    category: 'Peptide',
    description: 'Selective growth hormone secretagogue peptide for ghrelin receptor studies.',
    price: 50,
    form: 'Lyophilized',
    cas: '170851-70-4'
  },
];

const categories = ['All', 'Peptide', 'Copper Peptide', 'Blend'];

export const ShopPage = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [sortBy, setSortBy] = useState('name');
  const [viewMode, setViewMode] = useState('grid');

  const filteredProducts = allProducts
    .filter(product => {
      const matchesSearch = product.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                           product.description.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesCategory = selectedCategory === 'All' || product.category === selectedCategory;
      return matchesSearch && matchesCategory;
    })
    .sort((a, b) => {
      if (sortBy === 'name') return a.name.localeCompare(b.name);
      if (sortBy === 'price-low') return a.price - b.price;
      if (sortBy === 'price-high') return b.price - a.price;
      return 0;
    });

  return (
    <div className="min-h-screen py-12" data-testid="shop-page">
      <div className="max-w-7xl mx-auto px-4 md:px-8">
        {/* Page header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">
            Product Catalog
          </p>
          <h1 className="text-4xl md:text-5xl font-bold text-white mb-4">
            RESEARCH PEPTIDES
          </h1>
          <p className="text-[#A1A1AA] max-w-2xl">
            Browse our selection of ultra-pure research compounds. All products are intended 
            strictly for in-vitro laboratory research only.
          </p>
        </motion.div>

        {/* Filters bar */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-[#0A0A0A] border border-white/10 p-4 md:p-6 mb-8"
        >
          <div className="flex flex-col md:flex-row gap-4">
            {/* Search */}
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-[#52525B]" />
              <Input
                type="text"
                placeholder="Search peptides..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10 bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white placeholder:text-[#52525B]"
                data-testid="search-input"
              />
            </div>

            {/* Category filter */}
            <Select value={selectedCategory} onValueChange={setSelectedCategory}>
              <SelectTrigger 
                className="w-full md:w-48 bg-[#1C1C1E] border-white/10 h-12 rounded-none"
                data-testid="category-filter"
              >
                <SelectValue placeholder="Category" />
              </SelectTrigger>
              <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                {categories.map(cat => (
                  <SelectItem key={cat} value={cat} className="hover:bg-[#FF3B30]/10">
                    {cat}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>

            {/* Sort */}
            <Select value={sortBy} onValueChange={setSortBy}>
              <SelectTrigger 
                className="w-full md:w-48 bg-[#1C1C1E] border-white/10 h-12 rounded-none"
                data-testid="sort-filter"
              >
                <SelectValue placeholder="Sort by" />
              </SelectTrigger>
              <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                <SelectItem value="name" className="hover:bg-[#FF3B30]/10">Name A-Z</SelectItem>
                <SelectItem value="price-low" className="hover:bg-[#FF3B30]/10">Price: Low to High</SelectItem>
                <SelectItem value="price-high" className="hover:bg-[#FF3B30]/10">Price: High to Low</SelectItem>
              </SelectContent>
            </Select>

            {/* View mode toggle */}
            <div className="flex border border-white/10">
              <button
                onClick={() => setViewMode('grid')}
                className={`p-3 ${viewMode === 'grid' ? 'bg-[#FF3B30] text-white' : 'text-[#52525B] hover:text-white'}`}
                data-testid="grid-view-btn"
              >
                <Grid3X3 className="w-5 h-5" />
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`p-3 ${viewMode === 'list' ? 'bg-[#FF3B30] text-white' : 'text-[#52525B] hover:text-white'}`}
                data-testid="list-view-btn"
              >
                <LayoutList className="w-5 h-5" />
              </button>
            </div>
          </div>
        </motion.div>

        {/* Results count */}
        <div className="flex justify-between items-center mb-6">
          <p className="text-sm text-[#A1A1AA]">
            Showing <span className="text-white font-semibold">{filteredProducts.length}</span> products
          </p>
        </div>

        {/* Products grid */}
        {filteredProducts.length > 0 ? (
          <div className={`grid gap-6 ${
            viewMode === 'grid' 
              ? 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-4' 
              : 'grid-cols-1'
          }`}>
            {filteredProducts.map((product, index) => (
              <ProductCard key={product.id} product={product} index={index} />
            ))}
          </div>
        ) : (
          <div className="text-center py-20">
            <p className="text-[#A1A1AA]">No products found matching your criteria.</p>
          </div>
        )}

        {/* Research disclaimer */}
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="mt-16 p-6 bg-[#0A0A0A] border border-white/10"
        >
          <p className="text-sm text-[#A1A1AA] text-center">
            <span className="text-[#FF3B30] font-semibold">RESEARCH USE ONLY</span> — All products 
            sold by Red Pepper Labs are intended strictly for in-vitro research and laboratory use only. 
            They are not intended for human or animal consumption, therapeutic use, or any clinical application.
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default ShopPage;

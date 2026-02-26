import { motion } from 'framer-motion';
import { FlaskConical, FileCheck, Beaker } from 'lucide-react';
import { Button } from './ui/button';

export const ProductCard = ({ product, index, onViewDetails }) => {
  const isIndividual = product.purchaseType === 'individual';
  const isBulkOnly = product.purchaseType === 'bulk-only';

  const getDisplayPrice = () => {
    if (isBulkOnly) {
      return `$${product.bulkPrice}/10`;
    }
    return `$${product.singlePrice}`;
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.5, delay: index * 0.05 }}
      className="bg-[#0A0A0A] border border-white/5 hover:border-[#FF3B30]/30 transition-all duration-300 group card-hover"
      data-testid={`product-card-${product.id}`}
    >
      {/* Image container */}
      <div className="product-image-container aspect-square relative">
        {/* Research badge */}
        <div className="absolute top-3 left-3 z-10">
          <span className="research-badge text-white">
            Research Only
          </span>
        </div>
        
        {/* Purity badge */}
        <div className="absolute top-3 right-3 z-10 flex flex-col gap-1">
          <span className="bg-[#1C1C1E] border border-white/10 px-2 py-1 text-[10px] font-semibold text-[#34C759]">
            99%+ PURE
          </span>
          {isBulkOnly && (
            <span className="bg-[#FF9500]/20 border border-[#FF9500]/30 px-2 py-1 text-[10px] font-semibold text-[#FF9500]">
              BULK ONLY
            </span>
          )}
        </div>

        {/* Product image placeholder */}
        <div className="w-full h-full flex items-center justify-center">
          <FlaskConical className="w-20 h-20 text-[#FF3B30]/30 group-hover:text-[#FF3B30]/50 transition-colors" />
        </div>
      </div>

      {/* Content */}
      <div className="p-5">
        {/* Category */}
        <p className="text-[10px] text-[#A1A1AA] uppercase tracking-widest mb-2">
          {product.category}
        </p>

        {/* Name */}
        <h3 className="text-lg font-bold text-white mb-1 group-hover:text-[#FF3B30] transition-colors">
          {product.name}
        </h3>
        
        {/* Dosage */}
        <p className="text-sm text-[#52525B] mb-3">
          {product.dosage}
        </p>

        {/* Description */}
        <p className="text-sm text-[#A1A1AA] mb-4 line-clamp-2">
          {product.description}
        </p>

        {/* Specs */}
        <div className="flex items-center gap-4 mb-4 text-xs text-[#52525B]">
          <span className="flex items-center gap-1">
            <Beaker className="w-3 h-3" />
            {product.form}
          </span>
        </div>

        {/* Price */}
        <div className="flex items-center justify-between">
          <div>
            <span className="text-xs text-[#A1A1AA]">
              {isBulkOnly ? 'Bulk Price' : 'From'}
            </span>
            <p className="text-xl font-bold text-white">{getDisplayPrice()}</p>
            {isIndividual && product.bulkPrice && (
              <p className="text-xs text-[#52525B]">
                or 10 for ${product.bulkPrice}
              </p>
            )}
          </div>
          <Button 
            onClick={() => onViewDetails(product)}
            className="bg-[#1C1C1E] hover:bg-[#FF3B30] text-white rounded-none px-4 h-10 text-sm font-semibold transition-all duration-300"
            data-testid={`view-product-${product.id}`}
          >
            View Details
          </Button>
        </div>

        {/* COA indicator */}
        <div className="mt-4 pt-4 border-t border-white/5 flex items-center gap-2 text-xs text-[#A1A1AA]">
          <FileCheck className="w-4 h-4 text-[#34C759]" />
          COA Available
        </div>
      </div>
    </motion.div>
  );
};

export default ProductCard;

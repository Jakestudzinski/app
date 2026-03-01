import { useState } from 'react';

const DEFAULT_VIAL_IMG = "https://customer-assets.emergentagent.com/job_4887aa15-a4c1-4806-8e35-4dff2e3882cb/artifacts/6te8297f_image%20%2846%29.jpg";

const ProductImage = ({ product, className = "", size = "md" }) => {
  const [error, setError] = useState(false);
  const customUrl = product?.imageUrl;
  const src = (!error && customUrl) ? customUrl : DEFAULT_VIAL_IMG;
  const showOverlay = src === DEFAULT_VIAL_IMG;

  const sizeClasses = {
    sm: "w-20 h-20",
    md: "w-32 h-32",
    lg: "w-48 h-48",
  };

  return (
    <div className={`relative ${sizeClasses[size] || sizeClasses.md} ${className}`}>
      <img
        src={src}
        alt={product?.name || "Product"}
        className="w-full h-full object-contain"
        onError={() => setError(true)}
      />
      {showOverlay && product?.name && (
        <div className="absolute bottom-0 left-0 right-0 text-center pb-1 bg-gradient-to-t from-black/70 to-transparent pt-4">
          <p className="text-[10px] font-bold text-white leading-tight px-1 drop-shadow-md">
            {product.name}
          </p>
          {product.dosage && (
            <p className="text-[8px] text-white/80 drop-shadow-md">
              {product.dosage}
            </p>
          )}
        </div>
      )}
    </div>
  );
};

export default ProductImage;

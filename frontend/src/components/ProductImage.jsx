import { useState } from 'react';
import { getProductImage } from '../data/productImages';

const ProductImage = ({ productId, product, alt, className = "" }) => {
  const [error, setError] = useState(false);
  const id = productId || product?.id;
  const imgData = id ? getProductImage(id) : null;
  const customUrl = product?.imageUrl;

  // Priority: custom URL from product > productImages lookup > fallback
  const src = (!error && customUrl) ? customUrl : (imgData?.url || '');
  const position = (!customUrl || error) ? imgData?.position : null;

  return (
    <div className={`w-full h-full relative ${className}`}>
      {position ? (
        <div
          className="w-full h-full"
          style={{
            backgroundImage: `url(${src})`,
            backgroundSize: '600% 500%',
            backgroundPosition: `${position.x}% ${position.y}%`,
            backgroundRepeat: 'no-repeat',
          }}
          role="img"
          aria-label={alt || 'Product'}
        />
      ) : (
        <img
          src={src}
          alt={alt || 'Product'}
          className="w-full h-full object-cover"
          onError={() => setError(true)}
        />
      )}
    </div>
  );
};

export default ProductImage;

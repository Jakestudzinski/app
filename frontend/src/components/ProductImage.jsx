import { useState } from 'react';
import { getProductImage, BLANK_VIAL } from '../data/productImages';

const ProductImage = ({ productId, product, alt, className = "" }) => {
  const [error, setError] = useState(false);
  const id = productId || product?.id;
  const imgData = id ? getProductImage(id) : null;
  const customUrl = product?.imageUrl;

  // Priority: custom URL from product > productImages lookup > fallback
  const src = (!error && customUrl) ? customUrl : (imgData?.url || '');
  const position = (!customUrl || error) ? imgData?.position : null;

  // Show text overlay on blank vial (no custom image AND fallback/blank vial)
  const showOverlay = !customUrl && imgData?.isBlankVial;
  const productName = product?.name || alt || '';
  const productDosage = product?.dosage || '';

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
        <>
          <img
            src={src}
            alt={alt || 'Product'}
            className="w-full h-full object-cover"
            onError={() => setError(true)}
          />
          {showOverlay && productName && (
            <div
              className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none"
              style={{ paddingTop: '52%' }}
            >
              <span
                className="block text-center font-bold leading-tight"
                style={{
                  color: '#1a1a1a',
                  fontSize: 'clamp(14px, 4.5vw, 22px)',
                  fontFamily: 'Arial, Helvetica, sans-serif',
                  textShadow: '0 0 2px rgba(255,255,255,0.3)',
                  maxWidth: '55%',
                  lineHeight: '1.15',
                }}
              >
                {productName}
              </span>
              {productDosage && (
                <span
                  className="block text-center font-bold"
                  style={{
                    color: '#1a1a1a',
                    fontSize: 'clamp(12px, 3.5vw, 18px)',
                    fontFamily: 'Arial, Helvetica, sans-serif',
                    textShadow: '0 0 2px rgba(255,255,255,0.3)',
                    marginTop: '2px',
                  }}
                >
                  {productDosage}
                </span>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default ProductImage;

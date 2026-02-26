import { getProductImage } from '../data/productImages';

export const ProductImage = ({ productId, alt, className = '' }) => {
  const { url, position } = getProductImage(productId);
  
  // If no position, show full image
  if (!position) {
    return (
      <img 
        src={url} 
        alt={alt}
        className={`w-full h-full object-cover ${className}`}
      />
    );
  }
  
  // Use object-position to crop to specific vial
  return (
    <div className={`w-full h-full overflow-hidden ${className}`}>
      <img 
        src={url} 
        alt={alt}
        className="w-[600%] h-[500%] object-cover"
        style={{
          objectPosition: `${position.x}% ${position.y}%`,
          transform: 'scale(1)',
        }}
      />
    </div>
  );
};

export default ProductImage;

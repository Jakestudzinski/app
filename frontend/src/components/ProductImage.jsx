import { getProductImage } from '../data/productImages';

export const ProductImage = ({ productId, alt, className = '' }) => {
  const { url, position } = getProductImage(productId);
  
  // If no position, show full image (dedicated image)
  if (!position) {
    return (
      <img 
        src={url} 
        alt={alt}
        className={`w-full h-full object-cover ${className}`}
      />
    );
  }
  
  // Use background-image sprite technique for grid crops
  return (
    <div 
      className={`w-full h-full ${className}`}
      role="img"
      aria-label={alt}
      style={{
        backgroundImage: `url(${url})`,
        backgroundSize: '600% 500%',
        backgroundPosition: `${position.x}% ${position.y}%`,
        backgroundRepeat: 'no-repeat',
      }}
    />
  );
};

export default ProductImage;

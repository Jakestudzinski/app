// Product images mapping
// Individual product images for Red Pepper Labs

export const productImages = {
  // Individual product images
  'bac-water': 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/vsi57xmo_bacwater.jpg',
  'pinealon-10mg': 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/gnmxdz1f_image%20%285%29.jpg',
  'bpc-tb-combo': 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/gnmxdz1f_image%20%285%29.jpg',
  
  // Default vial grid image for products without individual images
  default: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/u6q3n8l1_all%20vials.jpg',
};

// Get image URL for a product
export const getProductImage = (productId) => {
  return productImages[productId] || productImages.default;
};

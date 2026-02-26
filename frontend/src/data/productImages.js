// Product images mapping for Red Pepper Labs
// Using CSS object-position to crop individual vials from the grid image

// Main vials grid image (6 columns x 5 rows approximately)
const VIALS_GRID = 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/u6q3n8l1_all%20vials.jpg';

// Individual images
const BAC_WATER_IMG = 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/vsi57xmo_bacwater.jpg';
const PINEALON_IMG = 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/gnmxdz1f_image%20%285%29.jpg';

// Grid positions for each product (percentage-based for object-position)
// Format: { x: percentage from left, y: percentage from top }
// The grid is approximately 6 columns x 5 rows
const gridPositions = {
  // Row 1 (top)
  'glp1-10mg-bulk': { x: 17, y: 10 },      // GLP-1 10mg
  'glp2-20mg-bulk': { x: 33, y: 10 },      // GLP-2 20mg  
  'glp3-10mg': { x: 50, y: 10 },           // GLP-3 10mg
  'glp3-20mg': { x: 67, y: 10 },           // GLP-3 20mg
  'bpc157-10mg': { x: 83, y: 10 },         // BPC-157 10mg
  
  // Row 2
  'tb500-10mg-bulk': { x: 0, y: 28 },      // TB-500 10mg
  'igf-1mg-bulk': { x: 33, y: 28 },        // IGF 1mg
  'cagrilintide-10mg-bulk': { x: 50, y: 28 }, // Cagrilintide 10mg
  'nad-500mg-bulk': { x: 67, y: 28 },      // NAD+ 500mg
  'ghkcu-100mg': { x: 83, y: 28 },         // GHK-Cu 100mg
  
  // Row 3
  'bpc-tb-combo': { x: 0, y: 46 },         // BPC+TB 5/5mg
  'motsc-10mg': { x: 17, y: 46 },          // MOTS-C 10mg
  'glow70-70mg-bulk': { x: 33, y: 46 },    // Glow70 70mg
  'klow80-80mg-bulk': { x: 50, y: 46 },    // Klow80 80mg
  'aod9604-5mg-bulk': { x: 67, y: 46 },    // AOD9604 5mg
  'tesa-10mg': { x: 83, y: 46 },           // Tesamorelin 10mg
  
  // Row 4
  'ipamorelin-5mg-bulk': { x: 0, y: 64 },  // Ipamorelin 5mg
  'ss31-10mg-bulk': { x: 17, y: 64 },      // SS-31 10mg
  'dsip-10mg-bulk': { x: 33, y: 64 },      // DSIP 10mg
  'kpv-10mg-bulk': { x: 50, y: 64 },       // KPV 10mg
  'epit-10mg-bulk': { x: 67, y: 64 },      // Epitalon 10mg
  'pt141-10mg-bulk': { x: 83, y: 64 },     // PT-141 10mg
  
  // Row 4 continued (columns 7-8)
  'semax-10mg-bulk': { x: 100, y: 64 },    // Semax 10mg (far right)
  'selank-10mg-bulk': { x: 100, y: 64 },   // Selank 10mg
  
  // Row 5
  'mt2-10mg-bulk': { x: 0, y: 82 },        // Melanotan 2 10mg
  'glutathione-750mcg-bulk': { x: 17, y: 82 }, // Glutathione 750mcg
  '5am1q-50mg': { x: 33, y: 82 },          // 5-Amino-1MQ 50mg
  'sermorelin-10mg-bulk': { x: 50, y: 82 }, // Sermorelin 10mg
};

// Get image URL and crop position for a product
export const getProductImage = (productId) => {
  // Special cases with dedicated images
  if (productId === 'bac-water') {
    return { url: BAC_WATER_IMG, position: null };
  }
  if (productId === 'pinealon-10mg') {
    return { url: PINEALON_IMG, position: null };
  }
  
  // Get grid position
  const position = gridPositions[productId];
  if (position) {
    return { url: VIALS_GRID, position };
  }
  
  // Default fallback - center of grid
  return { url: VIALS_GRID, position: { x: 50, y: 50 } };
};

// Export the grid image for components that need it
export const PRODUCT_GRID_IMAGE = VIALS_GRID;

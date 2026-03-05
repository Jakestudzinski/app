// Product images mapping for Red Pepper Labs
// Using CSS background-position to crop individual vials from the grid image
// Grid: 6 columns x 5 rows

const VIALS_GRID = 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/u6q3n8l1_all%20vials.jpg';

// Individual images for products not on the grid
const BAC_WATER_IMG = 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/6lclzor1_image%20%289%29.jpg';
const PINEALON_IMG = 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/gnmxdz1f_image%20%285%29.jpg';

// Dedicated product photos (uploaded by user)
const dedicatedImages = {
  'bpc-tb-combo': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/6ogw0ukm_image%20%2811%29.jpg',
  'bpc157-10mg': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/gu5g8ejx_image%20%2810%29.jpg',
  '5am1q-50mg': 'https://customer-assets.emergentagent.com/job_645c7c7f-b837-415d-bc49-551cfa690a2c/artifacts/by3adr20_image%20%2841%29.jpg',
  'aod9604-5mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/j8480zwe_image%20%287%29.jpg',
  'glow70-70mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/yca0ybh1_image%20%2816%29.jpg',
  'ghkcu-100mg': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/dzzra8ue_image%20%2815%29.jpg',
  'epit-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/oabvx18u_image%20%2814%29.jpg',
  'dsip-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/1u0i40mh_image%20%2813%29.jpg',
  'cagrilintide-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/pcu3thco_image%20%2812%29.jpg',
  'glutathione-750mcg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/u3f1w1dg_image%20%2821%29.jpg',
  'glp3-20mg': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/mwrz6t33_image%20%2820%29.jpg',
  'glp3-10mg': 'https://customer-assets.emergentagent.com/job_645c7c7f-b837-415d-bc49-551cfa690a2c/artifacts/1108dgt7_image%20%2838%29.jpg',
  'glp2-20mg-bulk': 'https://customer-assets.emergentagent.com/job_645c7c7f-b837-415d-bc49-551cfa690a2c/artifacts/6qdoqw8t_image%20%2839%29.jpg',
  'glp1-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/ep6ai64y_image%20%2817%29.jpg',
  'mt2-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/lgf54mue_image%20%2826%29.jpg',
  'kpv-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/kbysizst_image%20%2825%29.jpg',
  'klow80-80mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/g4ya0wbt_image%20%2824%29.jpg',
  'ipamorelin-5mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/ykdxmxcl_image%20%2823%29.jpg',
  'igf-1mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/32f3ttqj_image%20%2822%29.jpg',
  'semax-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/lqiksh6t_image%20%2831%29.jpg',
  'selank-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/ikc0mli0_image%20%2830%29.jpg',
  'pt141-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/spwzoesw_image%20%2829%29.jpg',
  'pinealon-10mg': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/diuffcnf_image%20%2828%29.jpg',
  'motsc-10mg': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/5ujbxd32_image%20%2827%29.jpg',
  'tb500-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/1a4on0m3_image%20%2834%29.jpg',
  'ss31-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/zlcnzvch_image%20%2833%29.jpg',
  'sermorelin-10mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/ho4zt7f7_image%20%2832%29.jpg',
  'tesa-10mg': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/6huzz8sq_image%20%2837%29.jpg',
  'nad-500mg-bulk': 'https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/t6mzzn3c_image%20%2836%29.jpg',
};

// Grid positions (percentage-based for background-position)
// 6 cols: 0, 20, 40, 60, 80, 100
// 5 rows: 0, 25, 50, 75, 100
const gridPositions = {
  // Row 1 (y=0): HGH, GLP-1, GLP-2, GLP-3 10mg, GLP-3 20mg, BPC-157
  'glp1-10mg-bulk': { x: 20, y: 0 },
  'glp2-20mg-bulk': { x: 40, y: 0 },
  'glp3-10mg': { x: 60, y: 0 },
  'glp3-20mg': { x: 80, y: 0 },
  'bpc157-10mg': { x: 100, y: 0 },

  // Row 2 (y=25): TB-500, HCG, IGF, Cagrilintide, NAD+, GHK-Cu
  'tb500-10mg-bulk': { x: 0, y: 25 },
  'igf-1mg-bulk': { x: 40, y: 25 },
  'cagrilintide-10mg-bulk': { x: 60, y: 25 },
  'nad-500mg-bulk': { x: 80, y: 25 },
  'ghkcu-100mg': { x: 100, y: 25 },

  // Row 3 (y=50): BPC+TB, MOTS-C, Glow70, Klow80, AOD9604, Tesamorelin
  'bpc-tb-combo': { x: 0, y: 50 },
  'motsc-10mg': { x: 20, y: 50 },
  'glow70-70mg-bulk': { x: 40, y: 50 },
  'klow80-80mg-bulk': { x: 60, y: 50 },
  'aod9604-5mg-bulk': { x: 80, y: 50 },
  'tesa-10mg': { x: 100, y: 50 },

  // Row 4 (y=75): Ipamorelin, SS-31, DSIP, KPV, Epitalon, PT-141
  'ipamorelin-5mg-bulk': { x: 0, y: 75 },
  'ss31-10mg-bulk': { x: 20, y: 75 },
  'dsip-10mg-bulk': { x: 40, y: 75 },
  'kpv-10mg-bulk': { x: 60, y: 75 },
  'epit-10mg-bulk': { x: 80, y: 75 },
  'pt141-10mg-bulk': { x: 100, y: 75 },

  // Row 5 (y=100): Semax, Selank, MT2, Glutathione, 5-Amino-1MQ, Sermorelin
  'semax-10mg-bulk': { x: 0, y: 100 },
  'selank-10mg-bulk': { x: 20, y: 100 },
  'mt2-10mg-bulk': { x: 40, y: 100 },
  'glutathione-750mcg-bulk': { x: 60, y: 100 },
  '5am1q-50mg': { x: 80, y: 100 },
  'sermorelin-10mg-bulk': { x: 100, y: 100 },
};

const BLANK_VIAL = 'https://customer-assets.emergentagent.com/job_850f5074-77fb-44c1-90f4-4648a2b37c04/artifacts/k4h22mjz_blank%20vial.jpg';

// Get image URL and crop position for a product
export const getProductImage = (productId) => {
  // Check dedicated individual photos first
  if (dedicatedImages[productId]) {
    return { url: dedicatedImages[productId], position: null };
  }
  if (productId === 'bac-water') {
    return { url: BAC_WATER_IMG, position: null };
  }

  const position = gridPositions[productId];
  if (position) {
    return { url: VIALS_GRID, position };
  }

  // Fallback — blank vial (text overlay handled by ProductImage component)
  return { url: BLANK_VIAL, position: null, isBlankVial: true };
};

export const PRODUCT_GRID_IMAGE = VIALS_GRID;
export { BLANK_VIAL };

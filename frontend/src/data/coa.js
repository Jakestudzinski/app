// COA Data for Red Pepper Labs
// Client names are masked (first + last letter only) to protect supplier information

export const coaData = [
  // Batch 1 COAs
  {
    id: 1,
    product: 'NAD+ 500mg',
    batchNumber: 'NJ1000',
    reportNumber: 'SNTEK2026010517051',
    purity: '99.0%',
    testDate: '2026-01-06',
    method: 'RP-HPLC/UHPLC',
    status: 'Verified',
    clientName: 'L**********e',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/e1v2kve2_coa22.jfif'
  },
  {
    id: 2,
    product: 'Glutathione 750mcg',
    batchNumber: 'GT1500',
    reportNumber: 'SNTEK2026010517054',
    purity: '99.3%',
    testDate: '2026-01-06',
    method: 'HPLC',
    status: 'Verified',
    clientName: 'L**********e',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/q09tmu6r_coa21.jfif'
  },
  {
    id: 3,
    product: 'GHK-Cu 100mg',
    batchNumber: 'CU100',
    reportNumber: 'SNTEK2025122410278',
    purity: '99.1%',
    testDate: '2025-12-24',
    method: 'HPLC',
    status: 'Verified',
    clientName: 'L**********e',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/8v59cj5o_coa19.jfif'
  },
  {
    id: 4,
    product: 'BPC-157 10mg',
    batchNumber: 'BC20',
    reportNumber: 'SNTEK2025122410276',
    purity: '99.5%',
    testDate: '2025-12-24',
    method: 'HPLC',
    status: 'Verified',
    clientName: 'L**********e',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/m3uqjf6t_coa18.jfif'
  },
];

// Helper function to mask client names
export const maskClientName = (name) => {
  if (!name || name.length < 2) return '***';
  return `${name[0]}${'*'.repeat(Math.max(name.length - 2, 1))}${name[name.length - 1]}`;
};

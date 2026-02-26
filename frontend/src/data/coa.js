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
  // Batch 2 COAs
  {
    id: 5,
    product: 'MOTS-C 10mg',
    batchNumber: '29106',
    reportNumber: 'Chromate-29106',
    purity: '99.615%',
    testDate: '2025-11-03',
    method: 'RP-HPLC',
    status: 'Verified',
    clientName: 'b***k',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/7tm5sr81_coa1.jfif'
  },
  {
    id: 6,
    product: 'Melanotan 2 10mg',
    batchNumber: '29502',
    reportNumber: 'Chromate-29502',
    purity: '99.358%',
    testDate: '2025-11-11',
    method: 'RP-HPLC',
    status: 'Verified',
    clientName: 'b***k',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/03xlhj64_coa2.jfif'
  },
  {
    id: 7,
    product: 'Tesamorelin 10mg',
    batchNumber: 'Z122-4801',
    reportNumber: 'Empower3-4801',
    purity: '99.61%',
    testDate: '2025-10-17',
    method: 'HPLC',
    status: 'Verified',
    clientName: 'J**********n',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/i5jeqgzx_coa3.jfif'
  },
  {
    id: 8,
    product: 'Semaglutide 10mg',
    batchNumber: 'Z122-5001',
    reportNumber: 'Empower3-5001',
    purity: '99.02%',
    testDate: '2025-10-31',
    method: 'HPLC',
    status: 'Verified',
    clientName: 'J**********n',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/4ry4gom2_coa4.jfif'
  },
  {
    id: 9,
    product: 'GLP-3 (Retatrutide) 20mg',
    batchNumber: 'Z122-4801R',
    reportNumber: 'Empower3-4801R',
    purity: '99.73%',
    testDate: '2025-10-17',
    method: 'HPLC',
    status: 'Verified',
    clientName: 'J**********n',
    imageUrl: 'https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/5l1w26sj_coa5.jfif'
  },
];

// Helper function to mask client names
export const maskClientName = (name) => {
  if (!name || name.length < 2) return '***';
  return `${name[0]}${'*'.repeat(Math.max(name.length - 2, 1))}${name[name.length - 1]}`;
};

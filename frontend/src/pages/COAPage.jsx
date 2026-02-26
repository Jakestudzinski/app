import { useState } from 'react';
import { motion } from 'framer-motion';
import { FileCheck, Download, Search, ExternalLink, Shield, Beaker, Mail, AlertCircle } from 'lucide-react';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../components/ui/table';

// Helper function to mask client name (show first and last letter only)
const maskClientName = (name) => {
  if (!name || name.length < 2) return '***';
  return `${name[0]}${'*'.repeat(Math.max(name.length - 2, 1))}${name[name.length - 1]}`;
};

// Sample COA data - will be replaced with real data when user provides COA files
// Client names are masked to protect supplier information
const coaData = [
  {
    id: 1,
    product: 'GLP-3 10mg',
    batchNumber: 'GLP3-2024-001',
    purity: '99.24%',
    testDate: '2024-01-15',
    method: 'HPLC',
    status: 'Verified',
    clientName: maskClientName('Peptide Sciences')
  },
  {
    id: 2,
    product: 'BPC-157 10mg',
    batchNumber: 'BPC-2024-002',
    purity: '99.18%',
    testDate: '2024-01-18',
    method: 'HPLC',
    status: 'Verified',
    clientName: maskClientName('Research Labs')
  },
  {
    id: 3,
    product: 'GHK-Cu 100mg',
    batchNumber: 'GHK-2024-003',
    purity: '99.32%',
    testDate: '2024-01-20',
    method: 'HPLC',
    status: 'Verified',
    clientName: maskClientName('Amino Co')
  },
  {
    id: 4,
    product: 'MOTS-C 10mg',
    batchNumber: 'MOT-2024-004',
    purity: '99.15%',
    testDate: '2024-01-22',
    method: 'HPLC',
    status: 'Verified',
    clientName: maskClientName('BioTech Labs')
  },
  {
    id: 5,
    product: 'TB-500 10mg',
    batchNumber: 'TB5-2024-005',
    purity: '99.21%',
    testDate: '2024-01-25',
    method: 'HPLC',
    status: 'Verified',
    clientName: maskClientName('Peptide Co')
  },
  {
    id: 6,
    product: 'Pinealon 10mg',
    batchNumber: 'PIN-2024-006',
    purity: '99.28%',
    testDate: '2024-01-28',
    method: 'HPLC',
    status: 'Verified',
    clientName: maskClientName('Neuro Labs')
  },
  {
    id: 7,
    product: 'NAD+ 500mg',
    batchNumber: 'NAD-2024-007',
    purity: '99.30%',
    testDate: '2024-02-01',
    method: 'HPLC',
    status: 'Verified',
    clientName: maskClientName('Cell Sciences')
  },
  {
    id: 8,
    product: 'Ipamorelin 5mg',
    batchNumber: 'IPA-2024-008',
    purity: '99.22%',
    testDate: '2024-02-05',
    method: 'HPLC',
    status: 'Verified',
    clientName: maskClientName('Growth Labs')
  },
];

export const COAPage = () => {
  const [searchQuery, setSearchQuery] = useState('');

  const filteredCOAs = coaData.filter(coa =>
    coa.product.toLowerCase().includes(searchQuery.toLowerCase()) ||
    coa.batchNumber.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="min-h-screen py-12" data-testid="coa-page">
      <div className="max-w-7xl mx-auto px-4 md:px-8">
        {/* Page header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">
            Quality Assurance
          </p>
          <h1 className="text-4xl md:text-5xl font-bold text-white mb-4">
            CERTIFICATES OF ANALYSIS
          </h1>
          <p className="text-[#A1A1AA] max-w-2xl">
            We ensure 99%+ purity through rigorous third-party testing. View and download 
            certificates for all our research compounds.
          </p>
        </motion.div>

        {/* Info cards */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12"
        >
          <div className="bg-[#0A0A0A] border border-white/10 p-6">
            <div className="feature-icon mb-4">
              <Shield className="w-6 h-6 text-[#FF3B30]" />
            </div>
            <h3 className="text-lg font-bold text-white mb-2">Third-Party Verified</h3>
            <p className="text-sm text-[#A1A1AA]">
              All testing performed by independent laboratories to ensure unbiased results.
            </p>
          </div>
          <div className="bg-[#0A0A0A] border border-white/10 p-6">
            <div className="feature-icon mb-4">
              <Beaker className="w-6 h-6 text-[#FF3B30]" />
            </div>
            <h3 className="text-lg font-bold text-white mb-2">HPLC Testing</h3>
            <p className="text-sm text-[#A1A1AA]">
              High-Performance Liquid Chromatography used for accurate purity analysis.
            </p>
          </div>
          <div className="bg-[#0A0A0A] border border-white/10 p-6">
            <div className="feature-icon mb-4">
              <FileCheck className="w-6 h-6 text-[#FF3B30]" />
            </div>
            <h3 className="text-lg font-bold text-white mb-2">Batch Specific</h3>
            <p className="text-sm text-[#A1A1AA]">
              Each COA corresponds to a specific production batch for full traceability.
            </p>
          </div>
        </motion.div>

        {/* Search */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mb-8"
        >
          <div className="relative max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-[#52525B]" />
            <Input
              type="text"
              placeholder="Search by product or batch number..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white placeholder:text-[#52525B]"
              data-testid="coa-search-input"
            />
          </div>
        </motion.div>

        {/* COA Table */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-[#0A0A0A] border border-white/10 overflow-hidden"
        >
          <div className="overflow-x-auto">
            <Table className="coa-table">
              <TableHeader>
                <TableRow className="border-white/10 hover:bg-transparent">
                  <TableHead className="text-[#A1A1AA]">Product</TableHead>
                  <TableHead className="text-[#A1A1AA]">Batch Number</TableHead>
                  <TableHead className="text-[#A1A1AA]">Purity</TableHead>
                  <TableHead className="text-[#A1A1AA]">Test Date</TableHead>
                  <TableHead className="text-[#A1A1AA]">Method</TableHead>
                  <TableHead className="text-[#A1A1AA]">Status</TableHead>
                  <TableHead className="text-[#A1A1AA] text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredCOAs.map((coa) => (
                  <TableRow 
                    key={coa.id} 
                    className="border-white/5 hover:bg-[#FF3B30]/5"
                    data-testid={`coa-row-${coa.id}`}
                  >
                    <TableCell className="font-semibold text-white">
                      {coa.product}
                    </TableCell>
                    <TableCell className="text-[#A1A1AA] font-mono text-sm">
                      {coa.batchNumber}
                    </TableCell>
                    <TableCell>
                      <span className="text-[#34C759] font-semibold">
                        {coa.purity}
                      </span>
                    </TableCell>
                    <TableCell className="text-[#A1A1AA]">
                      {coa.testDate}
                    </TableCell>
                    <TableCell className="text-[#A1A1AA]">
                      {coa.method}
                    </TableCell>
                    <TableCell>
                      <span className="inline-flex items-center gap-1 text-[#34C759] text-sm">
                        <FileCheck className="w-4 h-4" />
                        {coa.status}
                      </span>
                    </TableCell>
                    <TableCell className="text-right">
                      <Button
                        variant="ghost"
                        size="sm"
                        className="text-[#FF3B30] hover:text-white hover:bg-[#FF3B30] rounded-none"
                        data-testid={`download-coa-${coa.id}`}
                      >
                        <Download className="w-4 h-4 mr-2" />
                        Download
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </motion.div>

        {filteredCOAs.length === 0 && (
          <div className="text-center py-12">
            <p className="text-[#A1A1AA]">No certificates found matching your search.</p>
          </div>
        )}

        {/* Missing COA Notice */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="mt-8 p-6 bg-[#FF9500]/10 border border-[#FF9500]/30"
        >
          <div className="flex items-start gap-4">
            <AlertCircle className="w-6 h-6 text-[#FF9500] flex-shrink-0 mt-0.5" />
            <div>
              <h4 className="text-lg font-bold text-white mb-2">
                Can't Find Your COA?
              </h4>
              <p className="text-[#A1A1AA] mb-4">
                If a Certificate of Analysis for your product or batch is not listed above, 
                please contact us and we'll add it to the site promptly.
              </p>
              <a 
                href="mailto:support@redpep.shop?subject=COA Request"
                className="inline-flex items-center gap-2 text-[#FF9500] hover:text-[#FF3B30] transition-colors font-semibold"
              >
                <Mail className="w-4 h-4" />
                support@redpep.shop
              </a>
            </div>
          </div>
        </motion.div>

        {/* Request COA section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="mt-8 p-8 bg-[#0A0A0A] border border-white/10 text-center"
        >
          <FileCheck className="w-12 h-12 text-[#FF3B30] mx-auto mb-4" />
          <h3 className="text-2xl font-bold text-white mb-2">
            Need a Specific COA?
          </h3>
          <p className="text-[#A1A1AA] mb-6 max-w-lg mx-auto">
            If you can't find the certificate you're looking for, contact us with your 
            batch number and we'll provide it promptly.
          </p>
          <a href="mailto:support@redpep.shop?subject=COA Request">
            <Button
              className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-8 h-12 font-semibold btn-glow"
              data-testid="request-coa-btn"
            >
              Request Certificate
              <ExternalLink className="w-4 h-4 ml-2" />
            </Button>
          </a>
        </motion.div>

        {/* Disclaimer */}
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="mt-8 p-4 text-center"
        >
          <p className="text-xs text-[#52525B]">
            * Analysis reflects sample COA qualities and may vary slightly between batches. 
            All products are for research use only.
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default COAPage;

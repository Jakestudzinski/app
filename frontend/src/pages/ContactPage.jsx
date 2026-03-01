import { useState } from 'react';
import { motion } from 'framer-motion';
import { Mail, Clock, Send, MessageSquare, Phone } from 'lucide-react';
import { SEOHead, BreadcrumbSchema } from '../components/SEOHead';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { Button } from '../components/ui/button';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';

const contactInfo = [
  {
    icon: Mail,
    title: 'Email',
    value: 'support@redpep.shop',
    description: 'We respond within 24 hours'
  },
  {
    icon: Clock,
    title: 'Hours',
    value: 'Mon - Fri: 9AM - 6PM EST',
    description: 'Weekend support available'
  },
];

const inquiryTypes = [
  'General Inquiry',
  'Product Question',
  'Order Status',
  'COA Request',
  'Bulk Order',
  'Technical Support',
  'Other'
];

export const ContactPage = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    inquiryType: '',
    subject: '',
    message: ''
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    
    try {
      const res = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/contact`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });
      if (!res.ok) throw new Error('Failed to send');
      setSubmitted(true);
    } catch {
      alert('Failed to send message. Please try emailing us directly at support@redpep.shop');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  return (
    <div className="min-h-screen py-12" data-testid="contact-page">
      <SEOHead path="/contact" />
      <BreadcrumbSchema items={[{ name: 'Home', path: '/' }, { name: 'Contact', path: '/contact' }]} />
      <div className="max-w-7xl mx-auto px-4 md:px-8">
        {/* Page header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">
            Get In Touch
          </p>
          <h1 className="text-4xl md:text-5xl font-bold text-white mb-4">
            CONTACT US
          </h1>
          <p className="text-[#A1A1AA] max-w-2xl">
            Have a question about our products or need assistance with an order? 
            We're here to help. Reach out and our team will respond promptly.
          </p>
        </motion.div>

        <div className="grid lg:grid-cols-3 gap-12">
          {/* Contact info cards */}
          <motion.div
            initial={{ opacity: 0, x: -30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 }}
            className="lg:col-span-1 space-y-6"
          >
            {contactInfo.map((info, index) => (
              <div 
                key={info.title}
                className="bg-[#0A0A0A] border border-white/10 p-6 hover:border-[#FF3B30]/30 transition-colors"
              >
                <div className="feature-icon mb-4">
                  <info.icon className="w-5 h-5 text-[#FF3B30]" />
                </div>
                <h3 className="text-sm text-[#A1A1AA] uppercase tracking-wide mb-1">
                  {info.title}
                </h3>
                <p className="text-lg font-semibold text-white mb-1">
                  {info.value}
                </p>
                <p className="text-sm text-[#52525B]">
                  {info.description}
                </p>
              </div>
            ))}

            {/* Additional note */}
            <div className="p-6 bg-[#FF3B30]/5 border border-[#FF3B30]/20">
              <MessageSquare className="w-6 h-6 text-[#FF3B30] mb-3" />
              <p className="text-sm text-[#A1A1AA]">
                For urgent inquiries regarding active orders, please include your 
                order number in the subject line for faster assistance.
              </p>
            </div>
          </motion.div>

          {/* Contact form */}
          <motion.div
            initial={{ opacity: 0, x: 30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
            className="lg:col-span-2"
          >
            <div className="bg-[#0A0A0A] border border-white/10 p-8">
              {submitted ? (
                <motion.div
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="text-center py-12"
                >
                  <div className="w-16 h-16 bg-[#34C759]/20 rounded-full flex items-center justify-center mx-auto mb-6">
                    <Send className="w-8 h-8 text-[#34C759]" />
                  </div>
                  <h3 className="text-2xl font-bold text-white mb-2">
                    Message Sent!
                  </h3>
                  <p className="text-[#A1A1AA] mb-6">
                    Thank you for reaching out. We'll get back to you within 24 hours.
                  </p>
                  <Button
                    onClick={() => {
                      setSubmitted(false);
                      setFormData({ name: '', email: '', inquiryType: '', subject: '', message: '' });
                    }}
                    variant="outline"
                    className="border-white/20 text-white rounded-none"
                  >
                    Send Another Message
                  </Button>
                </motion.div>
              ) : (
                <form onSubmit={handleSubmit} className="space-y-6">
                  <div className="grid md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-sm font-medium text-[#A1A1AA] mb-2">
                        Your Name *
                      </label>
                      <Input
                        type="text"
                        required
                        value={formData.name}
                        onChange={(e) => handleChange('name', e.target.value)}
                        className="bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white"
                        placeholder="John Doe"
                        data-testid="contact-name-input"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-[#A1A1AA] mb-2">
                        Email Address *
                      </label>
                      <Input
                        type="email"
                        required
                        value={formData.email}
                        onChange={(e) => handleChange('email', e.target.value)}
                        className="bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white"
                        placeholder="john@research.edu"
                        data-testid="contact-email-input"
                      />
                    </div>
                  </div>

                  <div className="grid md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-sm font-medium text-[#A1A1AA] mb-2">
                        Inquiry Type *
                      </label>
                      <Select 
                        value={formData.inquiryType} 
                        onValueChange={(value) => handleChange('inquiryType', value)}
                      >
                        <SelectTrigger 
                          className="bg-[#1C1C1E] border-white/10 h-12 rounded-none"
                          data-testid="inquiry-type-select"
                        >
                          <SelectValue placeholder="Select type" />
                        </SelectTrigger>
                        <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                          {inquiryTypes.map(type => (
                            <SelectItem 
                              key={type} 
                              value={type}
                              className="hover:bg-[#FF3B30]/10"
                            >
                              {type}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-[#A1A1AA] mb-2">
                        Subject *
                      </label>
                      <Input
                        type="text"
                        required
                        value={formData.subject}
                        onChange={(e) => handleChange('subject', e.target.value)}
                        className="bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white"
                        placeholder="Brief description"
                        data-testid="contact-subject-input"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-[#A1A1AA] mb-2">
                      Message *
                    </label>
                    <Textarea
                      required
                      value={formData.message}
                      onChange={(e) => handleChange('message', e.target.value)}
                      className="bg-[#1C1C1E] border-white/10 rounded-none text-white min-h-[150px] resize-none"
                      placeholder="Please provide details about your inquiry..."
                      data-testid="contact-message-input"
                    />
                  </div>

                  <div className="flex items-center justify-between pt-4">
                    <p className="text-xs text-[#52525B]">
                      * Required fields
                    </p>
                    <Button
                      type="submit"
                      disabled={isSubmitting}
                      className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-8 h-12 font-semibold btn-glow disabled:opacity-50"
                      data-testid="submit-contact-btn"
                    >
                      {isSubmitting ? (
                        <>
                          <span className="loading-spinner mr-2" />
                          Sending...
                        </>
                      ) : (
                        <>
                          <Send className="w-4 h-4 mr-2" />
                          Send Message
                        </>
                      )}
                    </Button>
                  </div>
                </form>
              )}
            </div>
          </motion.div>
        </div>

        {/* Research disclaimer */}
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="mt-16 p-6 bg-[#0A0A0A] border border-white/10 text-center"
        >
          <p className="text-sm text-[#A1A1AA]">
            <span className="text-[#FF3B30] font-semibold">NOTE:</span> All inquiries 
            regarding product use must pertain to legitimate scientific research. 
            Red Pepper Labs products are for research use only and are not intended 
            for human or animal consumption.
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default ContactPage;

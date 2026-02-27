import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Send, Save, FileText, Trash2, Eye, Users, Code, Type } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Textarea } from '../../components/ui/textarea';

const DEFAULT_MESSAGE = `We have an exciting promotion just for you!

Check out our latest research peptides at unbeatable prices. For a limited time, enjoy special discounts on select products.

Visit our shop to see what's new!`;

const wrapInHtml = (text) => {
  const paragraphs = text.split('\n\n').filter(Boolean).map(p => 
    `<p style="color:#A1A1AA;font-size:14px;line-height:1.6;margin:0 0 16px;">${p.replace(/\n/g, '<br/>')}</p>`
  ).join('');
  return `<div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
  <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:4px 0;"></div>
  <div style="padding:32px 24px;">
    <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg" alt="Red Pepper Labs" style="height:48px;width:48px;margin-bottom:16px;" />
    ${paragraphs}
    <div style="text-align:center;margin:24px 0;">
      <a href="https://redpep.shop" style="display:inline-block;background:#FF3B30;color:#fff;padding:12px 32px;text-decoration:none;font-weight:bold;font-size:14px;">Shop Now</a>
    </div>
    <p style="color:#52525B;font-size:11px;text-align:center;margin-top:24px;">Red Pepper Labs | support@redpep.shop</p>
  </div>
</div>`;
};

export default function AdminEmailBlastPage() {
  const { token } = useAdminAuth();
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState(DEFAULT_MESSAGE);
  const [htmlBody, setHtmlBody] = useState('');
  const [editorMode, setEditorMode] = useState('write'); // 'write' or 'html'
  const [templates, setTemplates] = useState([]);
  const [blasts, setBlasts] = useState([]);
  const [templateName, setTemplateName] = useState('');
  const [showPreview, setShowPreview] = useState(false);
  const [sending, setSending] = useState(false);
  const [subscriberCount, setSubscriberCount] = useState(0);
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const getFinalHtml = () => editorMode === 'write' ? wrapInHtml(message) : htmlBody;

  useEffect(() => {
    Promise.all([
      fetch(`${API}/api/admin/email-templates`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/email-blasts`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/subscribers`, { headers }).then(r => r.json()),
    ]).then(([t, b, s]) => {
      setTemplates(t.templates || []);
      setBlasts(b.blasts || []);
      setSubscriberCount(s.active || 0);
    });
  }, [token]);

  const sendBlast = async () => {
    const body = getFinalHtml();
    if (!subject || !body) return alert('Subject and message are required');
    if (!window.confirm(`Send this email to ${subscriberCount} subscribers?`)) return;
    setSending(true);
    const res = await fetch(`${API}/api/admin/email-blast`, {
      method: 'POST', headers, body: JSON.stringify({ subject, htmlBody: body }),
    });
    const data = await res.json();
    if (res.ok) {
      alert(`Sending to ${data.recipientCount} subscribers!`);
      setBlasts(prev => [{ subject, recipientCount: data.recipientCount, sentAt: new Date().toISOString(), status: 'sending' }, ...prev]);
    } else {
      alert(data.detail || 'Failed to send');
    }
    setSending(false);
  };

  const saveTemplate = async () => {
    if (!templateName || !subject) return alert('Template name and subject required');
    const body = getFinalHtml();
    await fetch(`${API}/api/admin/email-templates`, {
      method: 'POST', headers, body: JSON.stringify({ name: templateName, subject, htmlBody: body, message: editorMode === 'write' ? message : '' }),
    });
    setTemplateName('');
    const res = await fetch(`${API}/api/admin/email-templates`, { headers });
    setTemplates((await res.json()).templates || []);
  };

  const deleteTemplate = async (id) => {
    await fetch(`${API}/api/admin/email-templates/${id}`, { method: 'DELETE', headers });
    setTemplates(prev => prev.filter(t => t.id !== id));
  };

  const loadTemplate = (t) => {
    setSubject(t.subject);
    if (t.message) {
      setMessage(t.message);
      setEditorMode('write');
    } else {
      setHtmlBody(t.htmlBody);
      setEditorMode('html');
    }
  };

  return (
    <div data-testid="admin-email-blast-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Email Blast</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">
            <Users className="w-3 h-3 inline mr-1" />
            {subscriberCount} active subscribers
          </p>
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Compose */}
        <div className="lg:col-span-2 space-y-4">
          <Input
            placeholder="Email subject line..."
            value={subject}
            onChange={e => setSubject(e.target.value)}
            className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
            data-testid="blast-subject-input"
          />

          {/* Mode toggle */}
          <div className="flex gap-1 bg-[#1C1C1E] p-1 w-fit">
            <button
              onClick={() => setEditorMode('write')}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold transition-colors ${editorMode === 'write' ? 'bg-[#FF3B30] text-white' : 'text-[#A1A1AA] hover:text-white'}`}
              data-testid="mode-write-btn"
            >
              <Type className="w-3 h-3" /> Write
            </button>
            <button
              onClick={() => { setEditorMode('html'); if (!htmlBody) setHtmlBody(wrapInHtml(message)); }}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold transition-colors ${editorMode === 'html' ? 'bg-[#FF3B30] text-white' : 'text-[#A1A1AA] hover:text-white'}`}
              data-testid="mode-html-btn"
            >
              <Code className="w-3 h-3" /> HTML
            </button>
          </div>

          {editorMode === 'write' ? (
            <Textarea
              placeholder="Write your message here... (paragraphs separated by blank lines)"
              value={message}
              onChange={e => setMessage(e.target.value)}
              className="bg-[#1C1C1E] border-white/10 rounded-none text-white text-sm min-h-[250px]"
              data-testid="blast-body-input"
            />
          ) : (
            <Textarea
              placeholder="HTML email body..."
              value={htmlBody}
              onChange={e => setHtmlBody(e.target.value)}
              className="bg-[#1C1C1E] border-white/10 rounded-none text-white font-mono text-sm min-h-[250px]"
              data-testid="blast-html-input"
            />
          )}

          <div className="flex gap-3">
            <Button
              onClick={sendBlast}
              disabled={sending || !subject || (editorMode === 'write' ? !message : !htmlBody)}
              className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none font-semibold"
              data-testid="send-blast-btn"
            >
              <Send className="w-4 h-4 mr-2" />
              {sending ? 'Sending...' : `Send to ${subscriberCount} Subscribers`}
            </Button>
            <Button
              variant="outline"
              onClick={() => setShowPreview(!showPreview)}
              className="border-white/10 text-[#A1A1AA] rounded-none"
              data-testid="preview-blast-btn"
            >
              <Eye className="w-4 h-4 mr-2" /> Preview
            </Button>
          </div>

          {/* Preview */}
          {showPreview && (
            <div className="bg-[#0A0A0A] border border-white/10 p-6" data-testid="blast-preview">
              <p className="text-xs text-[#A1A1AA] uppercase mb-3">Preview</p>
              <div className="bg-[#050505] p-4" dangerouslySetInnerHTML={{ __html: getFinalHtml() }} />
            </div>
          )}

          {/* Save template */}
          <div className="flex gap-2 pt-2">
            <Input
              placeholder="Template name..."
              value={templateName}
              onChange={e => setTemplateName(e.target.value)}
              className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white text-sm max-w-xs"
            />
            <Button size="sm" onClick={saveTemplate} variant="outline" className="border-white/10 text-[#A1A1AA] rounded-none h-9">
              <Save className="w-4 h-4 mr-1" /> Save Template
            </Button>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Templates */}
          <div>
            <p className="text-xs text-[#A1A1AA] uppercase mb-3">Saved Templates</p>
            {templates.length === 0 ? (
              <p className="text-sm text-[#52525B]">No templates saved yet.</p>
            ) : (
              <div className="space-y-2">
                {templates.map(t => (
                  <div key={t.id} className="bg-[#0A0A0A] border border-white/10 p-3 flex items-center justify-between">
                    <button onClick={() => loadTemplate(t)} className="text-sm text-white hover:text-[#FF3B30] text-left flex-1 truncate">
                      <FileText className="w-3 h-3 inline mr-2 text-[#A1A1AA]" />
                      {t.name}
                    </button>
                    <button onClick={() => deleteTemplate(t.id)} className="text-[#52525B] hover:text-[#FF3B30] ml-2">
                      <Trash2 className="w-3 h-3" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* History */}
          <div>
            <p className="text-xs text-[#A1A1AA] uppercase mb-3">Send History</p>
            {blasts.length === 0 ? (
              <p className="text-sm text-[#52525B]">No blasts sent yet.</p>
            ) : (
              <div className="space-y-2">
                {blasts.map((b, i) => (
                  <div key={i} className="bg-[#0A0A0A] border border-white/10 p-3">
                    <p className="text-sm text-white truncate">{b.subject}</p>
                    <div className="flex items-center gap-2 mt-1">
                      <span className={`text-[10px] font-bold uppercase px-1.5 py-0.5 ${b.status === 'sent' ? 'bg-[#34C759]/20 text-[#34C759]' : 'bg-[#FF9500]/20 text-[#FF9500]'}`}>
                        {b.status}
                      </span>
                      <span className="text-[10px] text-[#52525B]">{b.recipientCount} recipients</span>
                      <span className="text-[10px] text-[#52525B]">{b.sentAt?.slice(0, 10)}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

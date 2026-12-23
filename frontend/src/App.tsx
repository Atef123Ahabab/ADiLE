import { useState, useEffect, useCallback, useRef } from 'react';
import {
  Sparkles,
  Database,
  Download,
  Upload,
  Save,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  ChevronFirst,
  ChevronLast,
  Sun,
  Moon,
  Send,
  Loader2,
  AlertCircle,
  CheckCircle,
  XCircle,
  Info,
  FileText,
  BarChart2,
  Zap,
  Eye,
  EyeOff,
  Trash2,
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { useVirtualizer } from '@tanstack/react-virtual';
import { useDropzone } from 'react-dropzone';

// ============================================================
// Types
// ============================================================

interface AssetRow {
  asset_id: string;
  asset: string;
  centre: string;
  status: string;
  value_rm: number;
}

interface AssetFilters {
  q?: string;
  centre?: string;
  status?: string;
}

interface AssetsResponse {
  rows: AssetRow[];
  page: number;
  page_size: number;
  total_rows: number;
  summary: {
    total: number;
    available: number;
    maintenance: number;
    total_value_rm: number;
  };
  filters: AssetFilters;
}

interface AskResponse {
  success: boolean;
  intent: string;
  confidence: number;
  source: string;
  message: string;
  result?: number;
  records: AssetRow[];
  records_truncated: boolean;
  total_matched: number;
  calculation?: string;
  filters: Record<string, string | null>;
}

interface RagAskResponse {
  deterministic: AskResponse;
  rag_available: boolean;
  rag_verified: boolean;
  rag_answer?: string;
  rag_reason?: string;
  retrieved: AssetRow[];
}

interface HealthResponse {
  status: string;
  rows: number;
  max_upload_mb: number;
  rag_enabled: boolean;
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  askResponse?: AskResponse;
  ragResponse?: RagAskResponse;
  timestamp: Date;
}

type Theme = 'light' | 'dark';

// ============================================================
// Constants & Config
// ============================================================

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const SUGGESTION_QUESTIONS = [
  'How many laptops are at the Johor centre?',
  'Which assets need maintenance?',
  'What is the total acquisition value in Kuala Lumpur?',
  'Which projectors are available?',
  'When does the warranty for A001 expire?',
];

const CENTRES = ['Johor', 'Kuala Lumpur', 'Selangor'];
const STATUSES = ['Available', 'In use', 'Maintenance'];

// ============================================================
// Utility Functions
// ============================================================

const formatRM = (value: number): string => {
  return `RM ${value.toLocaleString()}`;
};

const formatNumber = (value: number): string => {
  return value.toLocaleString();
};

const generateId = () => Math.random().toString(36).substr(2, 9);

async function apiRequest<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }
  return response.json();
}

// ============================================================
// Components
// ============================================================

// Theme Toggle
function ThemeToggle({ theme, setTheme }: { theme: Theme; setTheme: (t: Theme) => void }) {
  return (
    <button
      onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
      className="p-2 rounded-lg bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
      aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
    >
      {theme === 'dark' ? <Sun className="w-5 h-5 text-yellow-500" /> : <Moon className="w-5 h-5 text-gray-700" />}
    </button>
  );
}

// Metrics Bar
function MetricsBar({ summary }: { summary: AssetsResponse['summary'] }) {
  const [animated, setAnimated] = useState({ total: 0, available: 0, maintenance: 0, value: 0 });

  useEffect(() => {
    const duration = 400;
    const startTime = Date.now();
    const animate = () => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setAnimated({
        total: Math.round(summary.total * eased),
        available: Math.round(summary.available * eased),
        maintenance: Math.round(summary.maintenance * eased),
        value: Math.round(summary.total_value_rm * eased),
      });
      if (progress < 1) requestAnimationFrame(animate);
    };
    requestAnimationFrame(animate);
  }, [summary]);

  const metrics = [
    { label: 'Total Assets', value: animated.total, format: formatNumber, icon: Database, color: 'blue' },
    { label: 'Available', value: animated.available, format: formatNumber, icon: CheckCircle, color: 'green' },
    { label: 'Maintenance', value: animated.maintenance, format: formatNumber, icon: AlertCircle, color: 'amber' },
    { label: 'Acquisition Value', value: animated.value, format: formatRM, icon: BarChart2, color: 'purple' },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
      {metrics.map((m, i) => (
        <motion.div
          key={m.label}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.1, duration: 0.3 }}
          className="bg-white dark:bg-gray-800 rounded-xl p-4 shadow-sm border border-gray-200 dark:border-gray-700"
        >
          <div className="flex items-center gap-3">
            <div className={`p-2 rounded-lg bg-${m.color}-100 dark:bg-${m.color}-900/30`}>
              <m.icon className={`w-5 h-5 text-${m.color}-600 dark:text-${m.color}-400`} />
            </div>
            <div>
              <p className="text-sm text-gray-500 dark:text-gray-400">{m.label}</p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white animate-count-up">
                {m.format(m.value)}
              </p>
            </div>
          </div>
        </motion.div>
      ))}
    </div>
  );
}

// NLP Badge
function NlpBadge({ intent, confidence, source }: { intent: string; confidence: number; source: string }) {
  const [expanded, setExpanded] = useState(false);
  const colors: Record<string, string> = {
    count: 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300',
    sum: 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300',
    list: 'bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-300',
    unknown: 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300',
    unsupported: 'bg-amber-100 text-amber-800 dark:bg-amber-900/30 dark:text-amber-300',
  };
  const sourceColors = {
    tfidf: 'bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-300',
    llm: 'bg-pink-100 text-pink-700 dark:bg-pink-900/30 dark:text-pink-300',
  };

  return (
    <details className="group" open={expanded} onToggle={() => setExpanded(!expanded)}>
      <summary className="flex items-center gap-2 cursor-pointer list-none">
        <span className={`px-2 py-1 rounded text-xs font-medium ${colors[intent] || colors.unknown}`}>
          {intent}
        </span>
        <span className="text-xs text-gray-500 dark:text-gray-400">
          {(confidence * 100).toFixed(0)}%
        </span>
        <span className={`px-2 py-1 rounded text-xs font-medium ${sourceColors[source as keyof typeof sourceColors] || sourceColors.tfidf}`}>
          {source === 'llm' ? 'Gemini' : 'TF-IDF'}
        </span>
        <Zap className={`w-4 h-4 ${source === 'llm' ? 'text-pink-500' : 'text-gray-400'}`} />
      </summary>
      <div className="mt-2 p-3 bg-gray-100 dark:bg-gray-800 rounded-lg text-xs font-mono">
        <pre>{JSON.stringify({ intent, confidence, source }, null, 2)}</pre>
      </div>
    </details>
  );
}

// RAG Chip
function RagChip({ ragAvailable, ragVerified, ragAnswer, ragReason, retrievedIds }: {
  ragAvailable: boolean;
  ragVerified: boolean;
  ragAnswer?: string;
  ragReason?: string;
  retrievedIds: string[];
}) {
  if (!ragAvailable) return null;

  if (ragVerified) {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="flex items-center gap-2 px-3 py-2 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg"
      >
        <CheckCircle className="w-4 h-4 text-green-600 dark:text-green-400" />
        <span className="text-sm font-medium text-green-800 dark:text-green-300">
          RAG · Verified · {retrievedIds.length} rows
        </span>
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="flex items-center gap-2 px-3 py-2 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-lg"
    >
      <XCircle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
      <span className="text-sm font-medium text-amber-800 dark:text-amber-300">
        AI answer rejected
      </span>
      {ragReason && (
        <span className="text-xs text-amber-700 dark:text-amber-300 ml-auto">{ragReason}</span>
      )}
    </motion.div>
  );
}

// Evidence Card
function EvidenceCard({ records, totalMatched, calculation }: {
  records: AssetRow[];
  totalMatched: number;
  calculation?: string;
}) {
  const displayRecords = records.slice(0, 200);
  const ids = displayRecords.map(r => r.asset_id);
  const showMore = totalMatched > 200;

  return (
    <div className="mt-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
      <div className="flex items-center justify-between mb-3">
        <h4 className="font-medium text-gray-900 dark:text-white">Supporting Evidence</h4>
        <span className="text-sm text-gray-500 dark:text-gray-400">
          Showing {displayRecords.length} of {totalMatched} matched {showMore ? '(truncated)' : ''}
        </span>
      </div>

      {/* Asset ID Chips */}
      <div className="flex flex-wrap gap-1.5 mb-3">
        {ids.slice(0, 20).map(id => (
          <span key={id} className="px-2 py-0.5 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded text-xs font-mono">
            {id}
          </span>
        ))}
        {ids.length > 20 && (
          <span className="px-2 py-0.5 text-gray-500 dark:text-gray-400 text-xs">
            +{ids.length - 20} more
          </span>
        )}
      </div>

      {/* Records Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-gray-500 dark:text-gray-400 border-b border-gray-200 dark:border-gray-700">
              <th className="pb-2 px-2">Asset ID</th>
              <th className="pb-2 px-2">Asset</th>
              <th className="pb-2 px-2">Centre</th>
              <th className="pb-2 px-2">Status</th>
              <th className="pb-2 px-2 text-right">Value (RM)</th>
            </tr>
          </thead>
          <tbody>
            {displayRecords.map((row, i) => (
              <tr key={row.asset_id} className={`border-b border-gray-100 dark:border-gray-800 ${i % 2 === 0 ? 'bg-white dark:bg-gray-800' : 'bg-gray-50 dark:bg-gray-900'}`}>
                <td className="py-2 px-2 font-mono">{row.asset_id}</td>
                <td className="py-2 px-2">{row.asset}</td>
                <td className="py-2 px-2">{row.centre}</td>
                <td className="py-2 px-2">
                  <span className={`px-2 py-0.5 rounded text-xs ${
                    row.status === 'Available' ? 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300' :
                    row.status === 'In use' ? 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300' :
                    'bg-amber-100 text-amber-800 dark:bg-amber-900/30 dark:text-amber-300'
                  }`}>
                    {row.status}
                  </span>
                </td>
                <td className="py-2 px-2 text-right font-mono">{formatRM(row.value_rm)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Calculation */}
      {calculation && (
        <div className="mt-3 p-3 bg-white dark:bg-gray-700 rounded border border-gray-200 dark:border-gray-600 font-mono text-sm">
          {calculation}
        </div>
      )}
    </div>
  );
}

// Message Bubble
function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === 'user';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
    >
      <div className={`max-w-[75%] ${isUser ? 'text-right' : 'text-left'}`}>
        {!isUser && (
          <div className="flex items-center gap-1.5 mb-1">
            <Sparkles className="w-4 h-4 text-purple-500" />
            <span className="px-2 py-0.5 bg-purple-100 dark:bg-purple-900/30 text-purple-800 dark:text-purple-300 text-xs rounded">
              AI
            </span>
          </div>
        )}
        <div
          className={`inline-block px-4 py-2 rounded-2xl ${
            isUser
              ? 'bg-blue-600 text-white rounded-tr-none'
              : 'bg-gray-100 dark:bg-gray-800 text-gray-900 dark:text-white rounded-tl-none'
          }`}
        >
          <p className="whitespace-pre-wrap">{message.content}</p>
        </div>

        {/* Assistant extras */}
        {!isUser && message.ragResponse && (
          <div className="mt-2 space-y-2">
            <RagChip
              ragAvailable={message.ragResponse.rag_available}
              ragVerified={message.ragResponse.rag_verified}
              ragAnswer={message.ragResponse.rag_answer}
              ragReason={message.ragResponse.rag_reason}
              retrievedIds={message.ragResponse.retrieved.map(r => r.asset_id)}
            />
            {message.ragResponse.rag_verified && message.ragResponse.rag_answer && (
              <div className="p-3 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg text-sm">
                {message.ragResponse.rag_answer}
              </div>
            )}
            {message.askResponse && (
              <>
                <NlpBadge
                  intent={message.askResponse.intent}
                  confidence={message.askResponse.confidence}
                  source={message.askResponse.source}
                />
                <EvidenceCard
                  records={message.askResponse.records}
                  totalMatched={message.askResponse.total_matched}
                  calculation={message.askResponse.calculation}
                />
              </>
            )}
          </div>
        )}
      </div>
    </motion.div>
  );
}

// Suggestion Chips
function SuggestionChips({ onSelect }: { onSelect: (q: string) => void }) {
  return (
    <div className="flex flex-wrap gap-2 mb-4">
      {SUGGESTION_QUESTIONS.map(q => (
        <button
          key={q}
          onClick={() => onSelect(q)}
          className="px-3 py-1.5 text-sm bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-full border border-gray-200 dark:border-gray-700 transition-colors"
        >
          {q}
        </button>
      ))}
    </div>
  );
}

// Composer
function Composer({ onSend, disabled }: { onSend: (q: string) => void; disabled: boolean }) {
  const [text, setText] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (text.trim() && !disabled) {
        onSend(text.trim());
        setText('');
      }
    }
  };

  return (
    <div className="flex gap-2">
      <textarea
        ref={textareaRef}
        value={text}
        onChange={e => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Ask a question... (Enter to send, Shift+Enter for new line)"
        disabled={disabled}
        rows={1}
        className="flex-1 px-4 py-2 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none min-h-[44px]"
        style={{ height: 'auto' }}
      />
      <button
        onClick={() => { if (text.trim() && !disabled) { onSend(text.trim()); setText(''); }}}
        disabled={disabled || !text.trim()}
        className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 transition-colors"
      >
        <Send className="w-4 h-4" />
        <span>Send</span>
        {disabled && <Loader2 className="w-4 h-4 animate-spin" />}
      </button>
    </div>
  );
}

// Chat Panel
function ChatPanel({ messages, onSend, isLoading }: { messages: Message[]; onSend: (q: string) => void; isLoading: boolean }) {
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="flex flex-col h-full bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-700 overflow-hidden">
      <div className="p-4 border-b border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
        <h3 className="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-purple-500" />
          ADiLE Chat
        </h3>
      </div>

      <div ref={containerRef} className="flex-1 overflow-y-auto p-4 space-y-2">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 dark:text-gray-400 py-12">
            <Sparkles className="w-12 h-12 mx-auto mb-4 opacity-50" />
            <p className="mb-2">Ask me anything about your assets</p>
            <p className="text-sm">Try one of the suggestions below</p>
          </div>
        )}
        {messages.map(msg => <MessageBubble key={msg.id} message={msg} />)}
        <div ref={messagesEndRef} />
      </div>

      <div className="p-4 border-t border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
        <SuggestionChips onSelect={onSend} />
        <Composer onSend={onSend} disabled={isLoading} />
      </div>
    </div>
  );
}

// CsvDropzone
function CsvDropzone({ onUpload, maxMb, isLoading }: { onUpload: (file: File) => Promise<void>; maxMb: number; isLoading: boolean }) {
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;
    if (!file.name.endsWith('.csv')) {
      setError('File must be a CSV');
      return;
    }
    if (file.size > maxMb * 1024 * 1024) {
      setError(`File exceeds ${maxMb}MB limit`);
      return;
    }
    setError(null);
    setProgress(0);
    try {
      await onUpload(file);
      setProgress(100);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Upload failed');
    }
  }, [onUpload, maxMb]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/csv': ['.csv'] },
    disabled: isLoading,
  });

  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl border-2 border-dashed border-gray-300 dark:border-gray-600 p-4 transition-colors"
      {...getRootProps()}
    >
      <input {...getInputProps()} />
      <div className="text-center">
        {isDragActive ? (
          <div className="text-blue-600 dark:text-blue-400">
            <Upload className="w-12 h-12 mx-auto mb-2" />
            <p>Drop CSV file here</p>
          </div>
        ) : (
          <>
            <Database className="w-12 h-12 mx-auto mb-2 text-gray-400" />
            <p className="text-gray-600 dark:text-gray-400 mb-1">
              Drag & drop a CSV file or click to browse
            </p>
            <p className="text-xs text-gray-500 dark:text-gray-400">
              Max size: {maxMb}MB · Header: Asset ID,Asset,Centre,Status,Value (RM)
            </p>
          </>
        )}
        {progress > 0 && progress < 100 && (
          <div className="mt-4">
            <div className="h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
              <motion.div
                className="h-full bg-blue-600"
                initial={{ width: 0 }}
                animate={{ width: `${progress}%` }}
                transition={{ duration: 0.3 }}
              />
            </div>
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">{Math.round(progress)}%</p>
          </div>
        )}
        {progress === 100 && (
          <div className="mt-4 text-green-600 dark:text-green-400 text-sm">
            Upload complete!
          </div>
        )}
        {error && (
          <div className="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg text-red-700 dark:text-red-300 text-sm">
            {error}
          </div>
        )}
      </div>
    </div>
  );
}

// Asset Table (Virtualized)
function AssetTable({ assets, onUpdate, onSave, onDownload, isSaving, changedRows }: {
  assets: AssetRow[];
  onUpdate: (id: string, field: keyof AssetRow, value: string | number) => void;
  onSave: () => Promise<void>;
  onDownload: () => void;
  isSaving: boolean;
  changedRows: Set<string>;
}) {
  const parentRef = useRef<HTMLDivElement>(null);
  const ROW_HEIGHT = 44;

  const virtualizer = useVirtualizer({
    count: assets.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => ROW_HEIGHT,
    overscan: 5,
  });

  const handleChange = (row: AssetRow, field: keyof AssetRow, value: string | number) => {
    onUpdate(row.asset_id, field, value);
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 overflow-hidden flex-1 flex flex-col">
      {/* Table Header */}
      <div className="sticky top-0 bg-gray-50 dark:bg-gray-900 border-b border-gray-200 dark:border-gray-700 px-4 py-2 flex items-center gap-2">
        <div className="w-24 font-semibold text-gray-700 dark:text-gray-300">Asset ID</div>
        <div className="flex-1 min-w-0 font-semibold text-gray-700 dark:text-gray-300 truncate">Asset</div>
        <div className="w-36 font-semibold text-gray-700 dark:text-gray-300">Centre</div>
        <div className="w-32 font-semibold text-gray-700 dark:text-gray-300">Status</div>
        <div className="w-28 font-semibold text-gray-700 dark:text-gray-300 text-right">Value (RM)</div>
      </div>

      {/* Virtualized Table Body */}
      <div
        ref={parentRef}
        className="flex-1 overflow-auto"
        style={{ height: '100%' }}
      >
        <div style={{ height: virtualizer.getTotalSize() }}>
          {virtualizer.getVirtualItems().map(virtualRow => (
            <motion.div
              key={assets[virtualRow.index].asset_id}
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: `${virtualRow.size}px`,
                transform: `translateY(${virtualRow.start}px)`,
              }}
              className={`flex items-center px-4 py-2 border-b border-gray-100 dark:border-gray-800 ${
                changedRows.has(assets[virtualRow.index].asset_id) ? 'highlight-row' : ''
              } ${virtualRow.index % 2 === 0 ? 'bg-white dark:bg-gray-800' : 'bg-gray-50 dark:bg-gray-900'}`}
            >
              <div className="w-24 font-mono text-xs text-gray-900 dark:text-white">
                {assets[virtualRow.index].asset_id}
              </div>
              <div className="flex-1 min-w-0 px-2">
                <input
                  type="text"
                  value={assets[virtualRow.index].asset}
                  onChange={e => handleChange(assets[virtualRow.index], 'asset', e.target.value)}
                  className="w-full px-2 py-1 bg-transparent border border-transparent focus:border-blue-500 focus:outline-none focus:bg-white dark:focus:bg-gray-700 rounded text-sm"
                />
              </div>
              <div className="w-36 px-2">
                <select
                  value={assets[virtualRow.index].centre}
                  onChange={e => handleChange(assets[virtualRow.index], 'centre', e.target.value)}
                  className="w-full px-2 py-1 bg-transparent border border-transparent focus:border-blue-500 focus:outline-none focus:bg-white dark:focus:bg-gray-700 rounded text-sm"
                >
                  {CENTRES.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>
              <div className="w-32 px-2">
                <select
                  value={assets[virtualRow.index].status}
                  onChange={e => handleChange(assets[virtualRow.index], 'status', e.target.value)}
                  className="w-full px-2 py-1 bg-transparent border border-transparent focus:border-blue-500 focus:outline-none focus:bg-white dark:focus:bg-gray-700 rounded text-sm"
                >
                  {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
                </select>
              </div>
              <div className="w-28 px-2 text-right">
                <input
                  type="number"
                  value={assets[virtualRow.index].value_rm}
                  onChange={e => handleChange(assets[virtualRow.index], 'value_rm', parseFloat(e.target.value) || 0)}
                  min="0"
                  step="100"
                  className="w-full px-2 py-1 bg-transparent border border-transparent focus:border-blue-500 focus:outline-none focus:bg-white dark:focus:bg-gray-700 rounded text-sm text-right font-mono"
                />
              </div>
            </motion.div>
          ))}
        </div>
      </div>

      {/* Empty State */}
      {assets.length === 0 && (
        <div className="flex-1 flex items-center justify-center text-gray-500 dark:text-gray-400">
          No assets found
        </div>
      )}
    </div>
  );
}

// Asset Panel
function AssetPanel({
  assetsResponse,
  onFetchAssets,
  onUpdateAsset,
  onSaveAssets,
  onDownloadAssets,
  onUploadCsv,
  maxUploadMb,
  isSaving,
  isUploading,
  changedRows,
}: {
  assetsResponse: AssetsResponse | null;
  onFetchAssets: (page: number, filters: AssetFilters) => void;
  onUpdateAsset: (id: string, field: keyof AssetRow, value: string | number) => void;
  onSaveAssets: () => Promise<void>;
  onDownloadAssets: () => void;
  onUploadCsv: (file: File) => Promise<void>;
  maxUploadMb: number;
  isSaving: boolean;
  isUploading: boolean;
  changedRows: Set<string>;
}) {
  const [filters, setFilters] = useState<AssetFilters>({ q: '', centre: '', status: '' });
  const [debouncedQ, setDebouncedQ] = useState('');

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedQ(filters.q);
      onFetchAssets(1, { ...filters, q: debouncedQ });
    }, 250);
    return () => clearTimeout(timer);
  }, [filters.q, filters.centre, filters.status]);

  if (!assetsResponse) return <div className="flex-1 flex items-center justify-center">Loading...</div>;

  return (
    <div className="flex flex-col h-full gap-4">
      {/* Filters */}
      <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4 space-y-3">
        <h4 className="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
          <Filter className="w-4 h-4" />
          Filters
        </h4>
        <div className="space-y-2">
          <input
            type="text"
            value={filters.q}
            onChange={e => setFilters(f => ({ ...f, q: e.target.value }))}
            placeholder="Search Asset ID or Asset..."
            className="w-full px-3 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <div className="grid grid-cols-2 gap-2">
            <select
              value={filters.centre || ''}
              onChange={e => setFilters(f => ({ ...f, centre: e.target.value || undefined }))}
              className="px-3 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Centres</option>
              {CENTRES.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
            <select
              value={filters.status || ''}
              onChange={e => setFilters(f => ({ ...f, status: e.target.value || undefined }))}
              className="px-3 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Statuses</option>
              {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
        </div>
      </div>

      {/* CsvDropzone */}
      <CsvDropzone
        onUpload={onUploadCsv}
        maxMb={maxUploadMb}
        isLoading={isUploading}
      />

      {/* Asset Table */}
      <div className="flex-1 flex flex-col min-h-0">
        <AssetTable
          assets={assetsResponse.rows}
          onUpdate={onUpdateAsset}
          onSave={onSaveAssets}
          onDownload={onDownloadAssets}
          isSaving={isSaving}
          changedRows={changedRows}
        />

        {/* Pagination */}
        <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900">
          <span className="text-sm text-gray-600 dark:text-gray-400">
            Page {assetsResponse.page} of {Math.ceil(assetsResponse.total_rows / assetsResponse.page_size) || 1}
            ({assetsResponse.total_rows} total)
          </span>
          <div className="flex items-center gap-1">
            <button
              onClick={() => onFetchAssets(1, { ...filters, q: debouncedQ })}
              disabled={assetsResponse.page === 1}
              className="p-1.5 rounded hover:bg-gray-200 dark:hover:bg-gray-700 disabled:opacity-50"
              aria-label="First page"
            ><ChevronFirst className="w-4 h-4" /></button>
            <button
              onClick={() => onFetchAssets(assetsResponse.page - 1, { ...filters, q: debouncedQ })}
              disabled={assetsResponse.page === 1}
              className="p-1.5 rounded hover:bg-gray-200 dark:hover:bg-gray-700 disabled:opacity-50"
              aria-label="Previous page"
            ><ChevronLeft className="w-4 h-4" /></button>
            <button
              onClick={() => onFetchAssets(assetsResponse.page + 1, { ...filters, q: debouncedQ })}
              disabled={assetsResponse.page >= Math.ceil(assetsResponse.total_rows / assetsResponse.page_size)}
              className="p-1.5 rounded hover:bg-gray-200 dark:hover:bg-gray-700 disabled:opacity-50"
              aria-label="Next page"
            ><ChevronRight className="w-4 h-4" /></button>
            <button
              onClick={() => onFetchAssets(Math.ceil(assetsResponse.total_rows / assetsResponse.page_size), { ...filters, q: debouncedQ })}
              disabled={assetsResponse.page >= Math.ceil(assetsResponse.total_rows / assetsResponse.page_size)}
              className="p-1.5 rounded hover:bg-gray-200 dark:hover:bg-gray-700 disabled:opacity-50"
              aria-label="Last page"
            ><ChevronLast className="w-4 h-4" /></button>
          </div>
        </div>
      </div>
    </div>
  );
}

// ============================================================
// Main App Component
// ============================================================

export default function App() {
  const [theme, setTheme] = useState<Theme>(() => {
    if (typeof window !== 'undefined') {
      return (localStorage.getItem('theme') as Theme) || 'dark';
    }
    return 'dark';
  });

  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [assetsResponse, setAssetsResponse] = useState<AssetsResponse | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [changedRows, setChangedRows] = useState<Set<string>>(new Set());
  const [originalAssets, setOriginalAssets] = useState<Record<string, AssetRow>>({});

  // Initialize theme
  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark');
    localStorage.setItem('theme', theme);
  }, [theme]);

  // Fetch initial data
  useEffect(() => {
    const loadHealth = async () => {
      try {
        const h = await apiRequest<HealthResponse>('/health');
        setHealth(h);
      } catch (e) {
        console.error('Failed to load health:', e);
      }
    };
    const loadAssets = async () => {
      try {
        const data = await apiRequest<AssetsResponse>('/assets?page=1&page_size=50');
        setAssetsResponse(data);
        setOriginalAssets(Object.fromEntries(data.rows.map(r => [r.asset_id, r])));
      } catch (e) {
        console.error('Failed to load assets:', e);
      }
    };
    loadHealth();
    loadAssets();
  }, []);

  const fetchAssets = useCallback(async (page: number, filters: AssetFilters) => {
    try {
      const params = new URLSearchParams({ page: String(page), page_size: '50' });
      if (filters.q) params.set('q', filters.q);
      if (filters.centre) params.set('centre', filters.centre);
      if (filters.status) params.set('status', filters.status);
      const data = await apiRequest<AssetsResponse>(`/assets?${params.toString()}`);
      setAssetsResponse(data);
    } catch (e) {
      console.error('Failed to fetch assets:', e);
    }
  }, []);

  const handleSend = useCallback(async (question: string) => {
    const userMsg: Message = { id: generateId(), role: 'user', content: question, timestamp: new Date() };
    setMessages(prev => [...prev, userMsg]);
    setIsLoading(true);

    try {
      const [askRes, ragRes] = await Promise.all([
        apiRequest<AskResponse>('/ask', {
          method: 'POST',
          body: JSON.stringify({ question }),
        }),
        apiRequest<RagAskResponse>('/rag-ask', {
          method: 'POST',
          body: JSON.stringify({ question, k: 8 }),
        }),
      ]);

      const assistantMsg: Message = {
        id: generateId(),
        role: 'assistant',
        content: askRes.message,
        askResponse: askRes,
        ragResponse: ragRes,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, assistantMsg]);
    } catch (e) {
      const errorMsg: Message = {
        id: generateId(),
        role: 'assistant',
        content: `Error: ${e instanceof Error ? e.message : 'Unknown error'}`,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const handleUpdateAsset = useCallback((id: string, field: keyof AssetRow, value: string | number) => {
    setAssetsResponse(prev => {
      if (!prev) return prev;
      const newRows = prev.rows.map(r =>
        r.asset_id === id ? { ...r, [field]: value } : r
      );
      return { ...prev, rows: newRows };
    });
    setChangedRows(prev => new Set([...prev, id]));
  }, []);

  const handleSaveAssets = useCallback(async () => {
    if (!assetsResponse) return;
    setIsSaving(true);
    try {
      const rowsToSend = assetsResponse.rows.map(r => ({
        'Asset ID': r.asset_id,
        Asset: r.asset,
        Centre: r.centre,
        Status: r.status,
        'Value (RM)': r.value_rm,
      }));
      await apiRequest('/assets', {
        method: 'PUT',
        body: JSON.stringify({ replace: true, rows: rowsToSend }),
      });
      setChangedRows(new Set());
      // Refresh to get confirmed state
      const params = new URLSearchParams({ page: String(assetsResponse.page), page_size: '50' });
      const fresh = await apiRequest<AssetsResponse>(`/assets?${params.toString()}`);
      setAssetsResponse(fresh);
      setOriginalAssets(Object.fromEntries(fresh.rows.map(r => [r.asset_id, r])));
    } catch (e) {
      alert(`Save failed: ${e instanceof Error ? e.message : 'Unknown error'}`);
    } finally {
      setIsSaving(false);
    }
  }, [assetsResponse]);

  const handleDownloadAssets = useCallback(() => {
    if (!assetsResponse) return;
    const csv = [
      ['Asset ID', 'Asset', 'Centre', 'Status', 'Value (RM)'].join(','),
      ...assetsResponse.rows.map(r =>
        [r.asset_id, r.asset, r.centre, r.status, r.value_rm].join(',')
      ),
    ].join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'adile_assets.csv';
    a.click();
    URL.revokeObjectURL(url);
  }, [assetsResponse]);

  const handleUploadCsv = useCallback(async (file: File) => {
    setIsUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const response = await fetch(`${API_BASE}/upload-csv`, {
        method: 'POST',
        body: formData,
      });
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Upload failed');
      }
      // Refresh everything
      const [freshAssets, freshHealth] = await Promise.all([
        apiRequest<AssetsResponse>('/assets?page=1&page_size=50'),
        apiRequest<HealthResponse>('/health'),
      ]);
      setAssetsResponse(freshAssets);
      setHealth(freshHealth);
      setOriginalAssets(Object.fromEntries(freshAssets.rows.map(r => [r.asset_id, r])));
      setChangedRows(new Set());
    } catch (e) {
      throw e;
    } finally {
      setIsUploading(false);
    }
  }, []);

  return (
    <div className={`min-h-screen ${theme === 'dark' ? 'dark' : ''} bg-gray-50 dark:bg-gray-900`}>
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white/80 dark:bg-gray-900/80 backdrop-blur-sm border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Sparkles className="w-8 h-8 text-purple-600 dark:text-purple-400" />
            <div>
              <h1 className="text-xl font-bold text-gray-900 dark:text-white">ADiLE</h1>
              <p className="text-xs text-gray-500 dark:text-gray-400">AI Asset Query & Reporting</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <ThemeToggle theme={theme} setTheme={setTheme} />
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-6 flex-1">
        {/* Metrics Bar */}
        {assetsResponse && (
          <MetricsBar summary={assetsResponse.summary} />
        )}

        {/* Grid Layout */}
        <div className="grid lg:grid-cols-3 gap-6 h-[calc(100vh-300px)] min-h-[600px]">
          {/* Chat Panel (2/3) */}
          <div className="lg:col-span-2 min-h-0">
            <ChatPanel
              messages={messages}
              onSend={handleSend}
              isLoading={isLoading}
            />
          </div>

          {/* Asset Panel (1/3) */}
          <div className="min-h-0">
            <AssetPanel
              assetsResponse={assetsResponse}
              onFetchAssets={fetchAssets}
              onUpdateAsset={handleUpdateAsset}
              onSaveAssets={handleSaveAssets}
              onDownloadAssets={handleDownloadAssets}
              onUploadCsv={handleUploadCsv}
              maxUploadMb={health?.max_upload_mb || 25}
              isSaving={isSaving}
              isUploading={isUploading}
              changedRows={changedRows}
            />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 dark:border-gray-700 py-4">
        <div className="max-w-7xl mx-auto px-4 text-center text-sm text-gray-500 dark:text-gray-400">
          Deterministic answers from data/assets.csv · Verified RAG with Gemini fallback
        </div>
      </footer>
    </div>
  );
}
import { useEffect, useMemo, useState } from 'react';
import {
  Activity, AlertOctagon, AlertTriangle, ArrowDownRight, ArrowUpRight, Bell,
  Building2, CalendarDays, Check, CheckCircle2, ChevronDown, ChevronLeft,
  ChevronRight, CircleAlert, Clock3, CreditCard, Download, ExternalLink, FileText,
  Filter, Gauge, Globe2, LayoutDashboard, ListFilter, LockKeyhole, LogOut, MapPin,
  Menu, MoreHorizontal, PanelLeftClose, PanelLeftOpen, Plus, Search, Settings,
  Eye, EyeOff, Shield, ShieldAlert, ShieldCheck, SlidersHorizontal, Sparkles, Store,
  TrendingUp, Users, WalletCards, X, Zap
} from 'lucide-react';
import {
  CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis
} from 'recharts';
import { apiErrorMessage, fraudApi, type ApiAlert, type ApiSummary, type ApiTransaction } from './services/fraudApi';

type Severity = 'Critical' | 'High' | 'Medium';
type AlertStatus = 'Monitoring' | 'Investigating' | 'Pending Review' | 'Resolved' | 'Card Frozen';
type PageKey = 'Overview' | 'Transactions' | 'Fraud Detection' | 'Investigations' | 'Customers' | 'Merchants' | 'Rules & Models' | 'Alerts' | 'Reports' | 'Compliance' | 'Admin Panel' | 'Profile';
type AccessRole = 'admin' | 'analyst' | 'viewer';
type AlertRecord = {
  id: string;
  title: string;
  segment: string;
  started: string;
  status: AlertStatus;
  owner: string;
  severity: Severity;
  risk: number;
  customer: string;
  card: string;
  merchant: string;
  amount: number;
  currency: string;
  transactionRef?: string;
  history?: Array<{ title: string; actor: string; timestamp: string }>;
  location: string;
  origin: string;
  destination: string;
  details: string;
  isDemo: boolean;
  createdAt: string;
};
type TransactionRecord = {
  id: string;
  customer: string;
  merchant: string;
  segment: string;
  amount: number;
  currency: string;
  time: string;
  risk: number;
  status: string;
  channel: string;
};

const seedAlerts: AlertRecord[] = [
  {
    id: 'ALT-003', title: 'High transaction volume observed in AU debit transactions',
    segment: 'AU Cards', started: '10 min ago', status: 'Monitoring', owner: 'Emily Wang',
    severity: 'High', risk: 86, customer: 'Olivia Bennett', card: '•••• 4821',
    merchant: 'Harbour Digital Goods', amount: 4820, currency: 'AUD', location: 'Sydney, AU',
    origin: 'Sydney, AU', destination: 'Singapore, SG',
    details: 'Transaction velocity is 4.8× above the account baseline. A cluster of rapid debit attempts was detected across two online merchants.',
    isDemo: true, createdAt: new Date(Date.now() - 10 * 60000).toISOString()
  },
  {
    id: 'ALT-002', title: 'Decline rate increase in APAC credit cards',
    segment: 'APAC Cards', started: '5 min ago', status: 'Investigating', owner: 'John Lee',
    severity: 'Critical', risk: 94, customer: 'Daniel Tan', card: '•••• 1946',
    merchant: 'Pacific Travel Network', amount: 1290, currency: 'SGD',
    location: 'Singapore, SG', origin: 'Singapore, SG', destination: 'Manila, PH',
    details: 'A sharp rise in issuer declines coincides with repeated authorisation attempts from an unfamiliar device and network.',
    isDemo: true, createdAt: new Date(Date.now() - 5 * 60000).toISOString()
  },
  {
    id: 'ALT-005', title: 'System downtime affecting ME card transactions',
    segment: 'ME Cards', started: '20 min ago', status: 'Resolved', owner: 'Amina Hassan',
    severity: 'Medium', risk: 42, customer: 'Noor Al-Mansoori', card: '•••• 6208',
    merchant: 'Emirates Retail Group', amount: 680, currency: 'AED',
    location: 'Dubai, AE', origin: 'Dubai, AE', destination: 'Dubai, AE',
    details: 'A payment gateway interruption generated a short-lived anomaly. Service recovered and no suspicious settlement activity remains.',
    isDemo: true, createdAt: new Date(Date.now() - 20 * 60000).toISOString()
  },
  {
    id: 'ALT-008', title: 'Multiple geo-mismatch logins detected on AS card app',
    segment: 'AS Cards', started: '10 min ago', status: 'Pending Review', owner: 'Mike Chen',
    severity: 'High', risk: 81, customer: 'Mei Lin', card: '•••• 7310',
    merchant: 'AsiaPay Mobile', amount: 2460, currency: 'USD',
    location: 'Hong Kong, HK', origin: 'Hong Kong, HK', destination: 'Jakarta, ID',
    details: 'The same customer profile generated login signals from two distant locations within a short period. Device continuity is not established.',
    isDemo: true, createdAt: new Date(Date.now() - 10 * 60000).toISOString()
  },
  {
    id: 'ALT-007', title: 'Incorrect transaction amounts flagged on AS card statements',
    segment: 'APAC Cards', started: '15 min ago', status: 'Monitoring', owner: 'Sara Lee',
    severity: 'Medium', risk: 57, customer: 'Arjun Rao', card: '•••• 9055',
    merchant: 'Metro Commerce', amount: 318, currency: 'INR',
    location: 'Bengaluru, IN', origin: 'Bengaluru, IN', destination: 'Bengaluru, IN',
    details: 'Statement amount variance exceeded the configured tolerance. The payment is being checked against the merchant settlement record.',
    isDemo: true, createdAt: new Date(Date.now() - 15 * 60000).toISOString()
  },
  {
    id: 'ALT-011', title: 'Unusual cross-border cash withdrawal pattern',
    segment: 'EU Payments', started: '32 min ago', status: 'Investigating', owner: 'James Morgan',
    severity: 'Critical', risk: 97, customer: 'Eva Schmidt', card: '•••• 2284',
    merchant: 'EuroCash Network', amount: 7600, currency: 'EUR',
    location: 'Frankfurt, DE', origin: 'Frankfurt, DE', destination: 'Lisbon, PT',
    details: 'Multiple cash withdrawals exceed the recent customer pattern and originate from a newly observed terminal network.',
    isDemo: true, createdAt: new Date(Date.now() - 32 * 60000).toISOString()
  },
  {
    id: 'ALT-012', title: 'New device and high-value purchase combination',
    segment: 'NA Retail', started: '41 min ago', status: 'Pending Review', owner: 'Priya Shah',
    severity: 'High', risk: 88, customer: 'Marcus Hill', card: '•••• 5149',
    merchant: 'Northline Electronics', amount: 3290, currency: 'USD',
    location: 'New York, US', origin: 'New York, US', destination: 'Toronto, CA',
    details: 'A newly registered device initiated a high-value purchase outside the account’s normal merchant and location profile.',
    isDemo: true, createdAt: new Date(Date.now() - 41 * 60000).toISOString()
  }
];

const seedTransactions: TransactionRecord[] = [
  { id: 'TXN-904821', customer: 'Olivia Bennett', merchant: 'Harbour Digital Goods', segment: 'AU Cards', amount: 4820, currency: 'AUD', time: '09:42:18', risk: 86, status: 'Flagged', channel: 'Online' },
  { id: 'TXN-904820', customer: 'Daniel Tan', merchant: 'Pacific Travel Network', segment: 'APAC Cards', amount: 1290, currency: 'SGD', time: '09:40:04', risk: 94, status: 'Blocked', channel: 'Mobile' },
  { id: 'TXN-904819', customer: 'Noor Al-Mansoori', merchant: 'Emirates Retail Group', segment: 'ME Cards', amount: 680, currency: 'AED', time: '09:38:51', risk: 18, status: 'Approved', channel: 'POS' },
  { id: 'TXN-904818', customer: 'Mei Lin', merchant: 'AsiaPay Mobile', segment: 'AS Cards', amount: 2460, currency: 'USD', time: '09:36:22', risk: 81, status: 'Review', channel: 'Online' },
  { id: 'TXN-904817', customer: 'Arjun Rao', merchant: 'Metro Commerce', segment: 'APAC Cards', amount: 318, currency: 'INR', time: '09:34:09', risk: 57, status: 'Review', channel: 'Mobile' },
  { id: 'TXN-904816', customer: 'Eva Schmidt', merchant: 'EuroCash Network', segment: 'EU Payments', amount: 7600, currency: 'EUR', time: '09:31:54', risk: 97, status: 'Blocked', channel: 'ATM' },
  { id: 'TXN-904815', customer: 'Marcus Hill', merchant: 'Northline Electronics', segment: 'NA Retail', amount: 3290, currency: 'USD', time: '09:29:16', risk: 88, status: 'Flagged', channel: 'Online' },
  { id: 'TXN-904814', customer: 'Aisha Rahman', merchant: 'Everyday Grocer', segment: 'ME Cards', amount: 74, currency: 'AED', time: '09:26:42', risk: 7, status: 'Approved', channel: 'POS' }
];

const chartSeed = [
  { time: '00:00', suspicious: 74, blocked: 22, reviews: 48, previous: 56 },
  { time: '04:00', suspicious: 112, blocked: 38, reviews: 62, previous: 88 },
  { time: '08:00', suspicious: 188, blocked: 76, reviews: 103, previous: 146 },
  { time: '12:00', suspicious: 142, blocked: 54, reviews: 84, previous: 164 },
  { time: '16:00', suspicious: 244, blocked: 108, reviews: 132, previous: 190 },
  { time: '20:00', suspicious: 286, blocked: 126, reviews: 156, previous: 224 }
];

const navItems: Array<{ label: PageKey; icon: typeof LayoutDashboard }> = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'Transactions', icon: WalletCards },
  { label: 'Fraud Detection', icon: ShieldAlert },
  { label: 'Investigations', icon: Search },
  { label: 'Customers', icon: Users },
  { label: 'Merchants', icon: Store },
  { label: 'Rules & Models', icon: SlidersHorizontal },
  { label: 'Alerts', icon: Bell },
  { label: 'Reports', icon: FileText },
  { label: 'Compliance', icon: ShieldCheck },
  { label: 'Admin Panel', icon: Settings },
  { label: 'Profile', icon: Users }
];

const rolePageAccess: Record<AccessRole, PageKey[]> = {
  admin: ['Overview', 'Transactions', 'Fraud Detection', 'Investigations', 'Customers', 'Merchants', 'Rules & Models', 'Alerts', 'Reports', 'Compliance', 'Admin Panel', 'Profile'],
  analyst: ['Overview', 'Transactions', 'Fraud Detection', 'Investigations', 'Customers', 'Merchants', 'Alerts', 'Reports', 'Compliance', 'Profile'],
  viewer: ['Overview', 'Transactions', 'Fraud Detection', 'Alerts', 'Reports', 'Compliance', 'Profile']
};

const initialRules = [
  { name: 'High-risk BIN range', description: 'Flag cards issued from monitored BIN ranges.', enabled: true, severity: 'High', hits: '1,284' },
  { name: 'Unusual transaction velocity', description: 'Detect rapid payment attempts above customer baseline.', enabled: true, severity: 'High', hits: '842' },
  { name: 'Geo-location mismatch', description: 'Identify location changes that are not physically plausible.', enabled: true, severity: 'Critical', hits: '327' },
  { name: 'Merchant anomaly score', description: 'Watch merchant behaviour outside its established pattern.', enabled: true, severity: 'Medium', hits: '214' },
  { name: 'New device surge', description: 'Increase scrutiny for first-seen device and account combinations.', enabled: false, severity: 'Medium', hits: '96' }
];

const chartTooltipStyle = {
  background: '#ffffff', border: '1px solid #e7ebf0', borderRadius: 10,
  boxShadow: '0 12px 28px rgba(24, 35, 49, .10)', fontSize: 12
};

function statusFromApi(status: string): AlertStatus {
  const value = (status || '').toUpperCase().replace(/_/g, ' ');
  if (value.includes('FROZEN')) return 'Card Frozen';
  if (value === 'RESOLVED' || value === 'CLOSED') return 'Resolved';
  if (value.includes('INVESTIGATING')) return 'Investigating';
  if (value === 'ASSIGNED' || value === 'PENDING REVIEW') return 'Pending Review';
  return 'Monitoring';
}

function severityFromApi(severity: string): Severity {
  const value = (severity || '').toUpperCase();
  return value === 'CRITICAL' ? 'Critical' : value === 'HIGH' ? 'High' : 'Medium';
}

function relativeTime(dateString: string): string {
  const time = new Date(dateString).getTime();
  if (!Number.isFinite(time)) return 'Just now';
  const minutes = Math.max(0, Math.floor((Date.now() - time) / 60000));
  if (minutes < 1) return 'Just now';
  if (minutes < 60) return minutes + ' min ago';
  const hours = Math.floor(minutes / 60);
  return hours < 24 ? hours + ' hr ago' : Math.floor(hours / 24) + ' days ago';
}

function mapApiAlert(item: ApiAlert): AlertRecord {
  return {
    id: item.id, title: item.title, segment: 'Global Payments', transactionRef: item.transaction_id,
    started: relativeTime(item.created_at), status: statusFromApi(item.status),
    owner: item.assigned_to ? 'Assigned analyst' : 'Unassigned',
    severity: severityFromApi(item.severity), risk: severityFromApi(item.severity) === 'Critical' ? 94 : severityFromApi(item.severity) === 'High' ? 82 : 55,
    customer: 'Customer profile linked to transaction', card: '•••• ••••',
    merchant: 'Merchant details in transaction record', amount: 0, currency: 'USD',
    location: 'Location data in transaction record', origin: 'Unknown', destination: 'Unknown',
    details: item.description || 'Review the linked transaction and model explanation for more context.',
    isDemo: false, createdAt: item.created_at
  };
}

function mapApiTransaction(item: ApiTransaction): TransactionRecord {
  return {
    id: item.transaction_id || item.id, customer: item.account_id || 'Account',
    merchant: item.merchant_category || 'Unclassified merchant', segment: item.country || 'Global',
    amount: item.amount, currency: item.currency || 'USD',
    time: new Date(item.timestamp || item.created_at || Date.now()).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
    risk: item.scoring?.risk_score || 0,
    status: item.scoring?.risk_tier === 'CRITICAL' || item.scoring?.risk_tier === 'HIGH' ? 'Flagged' : 'Approved',
    channel: 'API'
  };
}

function toBackendStatus(status: AlertStatus): string {
  return status === 'Card Frozen' ? 'CARD_FROZEN'
    : status === 'Resolved' ? 'RESOLVED'
    : status === 'Investigating' ? 'INVESTIGATING'
    : status === 'Pending Review' ? 'ASSIGNED' : 'OPEN';
}

function currencySymbol(currency: string): string {
  return ({ USD: '$', EUR: '€', GBP: '£', INR: '₹' } as Record<string, string>)[currency] || currency + ' ';
}

function money(amount: number, currency: string): string {
  return currencySymbol(currency) + amount.toLocaleString('en-US', { maximumFractionDigits: 0 });
}

function SeverityTag({ severity }: { severity: Severity }) {
  return <span className={'severity-tag severity-' + severity.toLowerCase()}>
    {severity === 'Critical' ? <AlertOctagon size={12} /> : severity === 'High' ? <AlertTriangle size={12} /> : <CircleAlert size={12} />}
    {severity}
  </span>;
}

function StatusTag({ status }: { status: AlertStatus }) {
  return <span className={'status-tag status-' + status.toLowerCase().replace(/ /g, '-')}>
    <span className="status-dot" />{status}
  </span>;
}

function MetricCard({ label, value, change, icon, tone, hint }: {
  label: string; value: string; change: string; icon: React.ReactNode; tone: string; hint: string;
}) {
  return <article className="metric-card">
    <div className="metric-top"><span className="metric-label">{label}</span><span className={'metric-icon ' + tone}>{icon}</span></div>
    <div className="metric-value">{value}</div>
    <div className="metric-bottom"><span className="metric-change"><ArrowUpRight size={13} />{change}</span><span className="metric-hint">{hint}</span></div>
  </article>;
}

function EmptyState({ title, copy }: { title: string; copy: string }) {
  return <div className="empty-state"><div className="empty-icon"><Search size={19} /></div><strong>{title}</strong><span>{copy}</span></div>;
}

function App() {
  const [page, setPage] = useState<PageKey>('Overview');
  const [collapsed, setCollapsed] = useState(false);
  const [region, setRegion] = useState('All Regions');
  const [timeframe, setTimeframe] = useState('Last 24 hours');
  const [currency, setCurrency] = useState('USD');
  const [search, setSearch] = useState('');
  const [severityFilter, setSeverityFilter] = useState('All');
  const [showFilters, setShowFilters] = useState(false);
  const [comparePeriods, setComparePeriods] = useState(false);
  const [visibleLines, setVisibleLines] = useState({ suspicious: true, blocked: true, reviews: true, previous: true });
  const [alerts, setAlerts] = useState<AlertRecord[]>(seedAlerts);
  const [transactions, setTransactions] = useState<TransactionRecord[]>(seedTransactions);
  const [selectedAlert, setSelectedAlert] = useState<AlertRecord | null>(null);
  const [createOpen, setCreateOpen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [exportOpen, setExportOpen] = useState(false);
  const [notificationSeen, setNotificationSeen] = useState(false);
  const [liveFeed, setLiveFeed] = useState(true);
  const [toast, setToast] = useState('');
  const [riskAdjustment, setRiskAdjustment] = useState(0);
  const [rules, setRules] = useState(initialRules);
  const [apiHealthy, setApiHealthy] = useState(false);
  const [apiToken, setApiToken] = useState(() => sessionStorage.getItem('sg-token') || '');
  const [apiEmail, setApiEmail] = useState(() => sessionStorage.getItem('sg-email') || '');
  const [apiRole, setApiRole] = useState(() => sessionStorage.getItem('sg-role') || '');
  const accessRole: AccessRole = (['admin', 'analyst', 'viewer'].includes(apiRole) ? apiRole : 'viewer') as AccessRole;
  const isAdmin = accessRole === 'admin';
  const canOperate = accessRole === 'admin' || accessRole === 'analyst';
  const [profileName, setProfileName] = useState(() => sessionStorage.getItem('sg-name') || 'SentinelGuard User');
  const [apiPassword, setApiPassword] = useState('');
  const [apiBusy, setApiBusy] = useState(false);
  const [apiError, setApiError] = useState('');
  const [remoteSummary, setRemoteSummary] = useState<ApiSummary | null>(null);
  const [remoteMode, setRemoteMode] = useState(false);
  const [form, setForm] = useState({ title: '', segment: 'APAC Cards', severity: 'High' as Severity, owner: 'Emily Wang' });

  const activeAlertCount = alerts.filter(a => !['Resolved', 'Card Frozen'].includes(a.status)).length;
  const criticalCount = alerts.filter(a => a.severity === 'Critical' && a.status !== 'Resolved').length;
  const riskScore = Math.max(720, 1258 + riskAdjustment + alerts.filter(a => a.status === 'Card Frozen').length * 4);

  useEffect(() => {
    if (!rolePageAccess[accessRole].includes(page)) setPage('Overview');
  }, [accessRole, page]);

  useEffect(() => {
    let alive = true;
    fraudApi.health().then(ok => { if (alive) setApiHealthy(ok); });
    return () => { alive = false; };
  }, []);

  useEffect(() => {
    if (!selectedAlert || selectedAlert.isDemo || !selectedAlert.transactionRef || !apiToken) return;
    let mounted = true;
    fraudApi.transaction(apiToken, selectedAlert.transactionRef).then(transaction => {
      if (!mounted) return;
      setSelectedAlert(current => current && current.id === selectedAlert.id ? {
        ...current,
        customer: transaction.account_id || current.customer,
        merchant: transaction.merchant_category || current.merchant,
        amount: transaction.amount ?? current.amount,
        currency: transaction.currency || current.currency,
        location: transaction.country || current.location,
        origin: transaction.country || current.origin,
        risk: transaction.scoring?.risk_score ?? current.risk,
      } : current);
    }).catch(() => { /* the alert remains usable when transaction detail is unavailable */ });
    return () => { mounted = false; };
  }, [selectedAlert?.id, apiToken]);

  useEffect(() => {
    if (!toast) return;
    const id = window.setTimeout(() => setToast(''), 3600);
    return () => window.clearTimeout(id);
  }, [toast]);

  useEffect(() => {
    if (!liveFeed) return;
    const id = window.setInterval(() => {
      const now = new Date();
      const suffix = String(now.getSeconds()).padStart(2, '0') + String(now.getMilliseconds()).slice(0, 2);
      const newTransaction: TransactionRecord = {
        id: 'TXN-LIVE-' + suffix, customer: ['Aarav Mehta', 'Sofia Laurent', 'Noah Williams'][Math.floor(Math.random() * 3)],
        merchant: ['Digital Market', 'Northstar Travel', 'MetroPay Online'][Math.floor(Math.random() * 3)],
        segment: ['APAC Cards', 'EU Payments', 'NA Retail'][Math.floor(Math.random() * 3)],
        amount: Math.round(120 + Math.random() * 2800), currency: 'USD',
        time: now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
        risk: 42 + Math.round(Math.random() * 54), status: Math.random() > .62 ? 'Flagged' : 'Approved', channel: 'Online'
      };
      setTransactions(current => [newTransaction, ...current].slice(0, 18));
      if (newTransaction.risk >= 84) {
        const newAlert: AlertRecord = {
          id: 'ALT-LIVE-' + suffix, title: 'Live risk signal from ' + newTransaction.merchant,
          segment: newTransaction.segment, started: 'Just now', status: 'Monitoring',
          owner: 'Unassigned', severity: newTransaction.risk >= 93 ? 'Critical' : 'High',
          risk: newTransaction.risk, customer: newTransaction.customer, card: '•••• 6074',
          merchant: newTransaction.merchant, amount: newTransaction.amount, currency: 'USD',
          location: 'Network origin pending', origin: 'New device', destination: 'Unverified',
          details: 'A simulated stream event crossed the configured demo risk threshold. Confirm the customer, device and merchant context before taking action.',
          isDemo: true, createdAt: now.toISOString()
        };
        setAlerts(current => [newAlert, ...current]);
        setRiskAdjustment(current => current + 7);
        setToast('Live feed generated a new high-risk alert.');
      }
    }, 15000);
    return () => window.clearInterval(id);
  }, [liveFeed]);

  const regionAlerts = useMemo(() => alerts.filter(alert => {
    if (region === 'All Regions') return true;
    if (region === 'APAC Cards') return /APAC|AU|AS/i.test(alert.segment);
    if (region === 'EU Payments') return /EU/i.test(alert.segment);
    if (region === 'NA Retail') return /NA/i.test(alert.segment);
    return /ME/i.test(alert.segment);
  }), [alerts, region]);

  const filteredAlerts = useMemo(() => regionAlerts.filter(alert => {
    const matchesText = !search || [alert.id, alert.title, alert.segment, alert.owner, alert.customer, alert.merchant].some(value => value.toLowerCase().includes(search.toLowerCase()));
    const matchesSeverity = severityFilter === 'All'
      || (severityFilter === 'Resolved' ? alert.status === 'Resolved'
        : alert.severity === severityFilter && alert.status !== 'Resolved');
    return matchesText && matchesSeverity;
  }), [regionAlerts, search, severityFilter]);

  const timeframeFactor = timeframe === 'Last 7 days' ? 1.7 : timeframe === 'Last 30 days' ? 2.8 : 1;
  const regionFactor = region === 'All Regions' ? 1 : region === 'APAC Cards' ? .74 : .42;
  const metricTotal = remoteSummary?.total_transactions ?? Math.round(284921 * timeframeFactor * regionFactor);
  const metricFlagged = remoteSummary?.flagged_total ?? Math.round((1258 + riskAdjustment) * timeframeFactor * regionFactor);
  const metricBlocked = alerts.filter(a => a.status === 'Card Frozen').length + Math.round(436 * timeframeFactor * regionFactor);
  const metricExposure = Math.round(2.4 * timeframeFactor * regionFactor * 10) / 10;
  const chartData = useMemo(() => chartSeed.map((point, index) => ({
    ...point,
    suspicious: Math.min(320, Math.round(point.suspicious * (timeframe === 'Last 7 days' ? 1.13 : timeframe === 'Last 30 days' ? 1.24 : 1) * regionFactor)),
    blocked: Math.min(320, Math.round(point.blocked * (timeframe === 'Last 7 days' ? 1.1 : timeframe === 'Last 30 days' ? 1.19 : 1) * regionFactor)),
    reviews: Math.min(320, Math.round(point.reviews * (timeframe === 'Last 7 days' ? 1.16 : timeframe === 'Last 30 days' ? 1.27 : 1) * regionFactor)),
    previous: Math.min(320, Math.round(point.previous * regionFactor * (index % 2 ? 1.02 : .96)))
  })), [timeframe, regionFactor]);

  const pageAlerts = filteredAlerts;
  const pageTransactions = useMemo(() => transactions.filter(row => {
    const matchesRegion = region === 'All Regions' || (region === 'APAC Cards' ? /APAC|AU|AS/i.test(row.segment) : row.segment.toLowerCase().includes(region.split(' ')[0].toLowerCase()));
    const matchesText = !search || [row.id, row.customer, row.merchant, row.segment].some(value => value.toLowerCase().includes(search.toLowerCase()));
    return matchesRegion && matchesText;
  }), [transactions, region, search]);

  const pushToast = (message: string) => setToast(message);

  async function connectApi() {
    setApiBusy(true);
    setApiError('');
    try {
      if (!apiEmail.trim() || !apiPassword) throw new Error('Enter your API account email and password.');
      const session = await fraudApi.login(apiEmail.trim(), apiPassword);
      if (!['admin','analyst','viewer'].includes(session.role.toLowerCase())) throw new Error('Your account role is not supported.');
      sessionStorage.setItem('sg-role', session.role.toLowerCase());
      sessionStorage.setItem('sg-name', session.email.split('@')[0]);
      sessionStorage.setItem('sg-token', session.access_token);
      sessionStorage.setItem('sg-email', session.email);
      setApiToken(session.access_token);
      setApiEmail(session.email);
      setApiRole(session.role.toLowerCase());
      setProfileName(session.email.split('@')[0]);
      const [summary, apiAlerts, apiTransactions] = await Promise.all([
        fraudApi.summary(session.access_token),
        fraudApi.alerts(session.access_token),
        fraudApi.transactions(session.access_token)
      ]);
      setRemoteSummary(summary);
      setAlerts(apiAlerts.map(mapApiAlert));
      setTransactions(apiTransactions.map(mapApiTransaction));
      setRemoteMode(true);
      setApiPassword('');
      setSettingsOpen(false);
      pushToast('Connected to the SentinelGuard fraud API.');
    } catch (error) {
      setApiError(apiErrorMessage(error));
    } finally {
      setApiBusy(false);
    }
  }

  function disconnectApi() {
    sessionStorage.removeItem('sg-token');
    sessionStorage.removeItem('sg-email');
    sessionStorage.removeItem('sg-role');
    sessionStorage.removeItem('sg-name');
    setApiRole('');
    setProfileName('SentinelGuard User');
    setApiToken('');
    setRemoteMode(false);
    setRemoteSummary(null);
    setAlerts(seedAlerts);
    setTransactions(seedTransactions);
    setSettingsOpen(false);
    pushToast('Disconnected. Demo workspace restored.');
  }

  async function updateAlertStatus(alert: AlertRecord, status: AlertStatus) {
    if (accessRole === 'viewer') {
      pushToast('Viewer accounts have read-only access.');
      return;
    }
    if (accessRole === 'analyst' && status === 'Card Frozen') {
      pushToast('Only administrators can freeze cards.');
      return;
    }
    if (!alert.isDemo && apiToken) {
      try {
        await fraudApi.updateAlert(apiToken, alert.id, {
          status: toBackendStatus(status),
          note: 'Updated from Sentinel Guard command center.'
        });
      } catch (error) {
        pushToast('API update failed: ' + apiErrorMessage(error));
        return;
      }
    }
    const event = {
      title: status === 'Card Frozen' ? 'Card freeze action recorded' : status === 'Resolved' ? 'Alert approved / resolved' : 'Escalated to analyst',
      actor: 'Current analyst',
      timestamp: new Date().toLocaleString(),
    };
    const nextOwner = status === 'Investigating' ? 'You · Fraud analyst' : alert.owner;
    const applyAction = (item: AlertRecord): AlertRecord => item.id === alert.id
      ? { ...item, status, owner: nextOwner, history: [event, ...(item.history || [])] }
      : item;
    setAlerts(current => current.map(applyAction));
    if (status === 'Resolved') setRiskAdjustment(value => value - 18);
    if (status === 'Card Frozen') setRiskAdjustment(value => value + 3);
    setSelectedAlert(current => current?.id === alert.id ? applyAction(current) : current);
    pushToast(status === 'Card Frozen' ? 'Card freeze action recorded in this workspace.'
      : status === 'Resolved' ? 'Alert resolved and removed from active risk.'
        : 'Alert escalated to the analyst queue.');
  }

  async function createAlert() {
    if (!canOperate) {
      pushToast('Your role cannot create alerts.');
      return;
    }
    if (!form.title.trim()) {
      pushToast('Add an alert title before submitting.');
      return;
    }
    const now = new Date();
    const suffix = String(now.getTime()).slice(-5);
    const newAlert: AlertRecord = {
      id: 'ALT-' + suffix, title: form.title.trim(), segment: form.segment,
      started: 'Just now', status: 'Pending Review', owner: form.owner,
      severity: form.severity, risk: form.severity === 'Critical' ? 96 : form.severity === 'High' ? 84 : 58,
      customer: 'Manual review required', card: '•••• ••••', merchant: 'Awaiting transaction link',
      amount: 0, currency: currency, location: 'Awaiting analyst review',
      origin: 'Not supplied', destination: 'Not supplied',
      details: 'Manually created incident. Attach transaction and customer evidence during triage.',
      isDemo: true, createdAt: now.toISOString()
    };
    if (apiToken) {
      try {
        await fraudApi.createAlert(apiToken, {
          title: form.title.trim(), segment: form.segment,
          severity: form.severity.toUpperCase(), owner: form.owner
        });
        pushToast('Alert created by the connected API.');
      } catch {
        pushToast('Manual alert saved in this demo session. Backend POST /alerts is not available yet.');
      }
    } else {
      pushToast('Manual alert added to the demo queue.');
    }
    setAlerts(current => [newAlert, ...current]);
    setRiskAdjustment(value => value + (form.severity === 'Critical' ? 28 : 17));
    setCreateOpen(false);
    setForm({ title: '', segment: 'APAC Cards', severity: 'High', owner: 'Emily Wang' });
  }

  function exportRows(format: 'csv' | 'json') {
    const rows = filteredAlerts.map(({ id, title, severity, segment, started, status, owner, risk }) => ({
      alert_id: id, title, severity, segment, started, status, owner, risk_score: risk
    }));
    let blob: Blob;
    let filename: string;
    if (format === 'json') {
      blob = new Blob([JSON.stringify(rows, null, 2)], { type: 'application/json' });
      filename = 'sentinel-guard-alerts.json';
    } else {
      const keys = Object.keys(rows[0] || { alert_id: '', title: '', severity: '', segment: '', started: '', status: '', owner: '', risk_score: '' });
      const escapeCell = (value: unknown) => '"' + String(value ?? '').replace(/"/g, '""') + '"';
      blob = new Blob([keys.join(',') + '\n' + rows.map(row => keys.map(key => escapeCell((row as Record<string, unknown>)[key])).join(',')).join('\n')], { type: 'text/csv;charset=utf-8' });
      filename = 'sentinel-guard-alerts.csv';
    }
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = filename;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
    setExportOpen(false);
    pushToast('Export generated for ' + rows.length + ' alerts.');
  }

  const navLabel = page;
  const activeNotifications = alerts.filter(a => a.severity === 'Critical' && a.status !== 'Resolved').slice(0, 3);

  if (window.location.pathname === '/admin/login' || window.location.search.includes('admin=login') || window.location.hash === '#/admin/login') return <AdminLoginPage />;
  if (!apiToken) return <AdminLoginPage />;

  return <div className={'app-shell ' + (collapsed ? 'sidebar-collapsed' : '')}>
    <aside className="sidebar">
      <div className="brand-row">
        <div className="brand-mark"><Shield size={20} strokeWidth={2.5} /></div>
        {!collapsed && <div className="brand-copy"><strong>Sentinel <span>Guard</span></strong><small>FRAUD INTELLIGENCE</small></div>}
      </div>
      <button className="collapse-control" onClick={() => setCollapsed(!collapsed)} title={collapsed ? 'Show panel' : 'Hide panel'}>
        {collapsed ? <PanelLeftOpen size={16} /> : <><PanelLeftClose size={16} /><span>Hide Panel</span></>}
      </button>
      <div className="nav-section-label">{!collapsed && (isAdmin ? 'ADMIN WORKSPACE' : accessRole === 'analyst' ? 'ANALYST WORKSPACE' : 'READ-ONLY WORKSPACE')}</div>
      <nav className="main-nav" aria-label="Main navigation">
        {navItems.filter(item => rolePageAccess[accessRole].includes(item.label)).map(item => {
          const Icon = item.icon;
          const itemLabel = item.label === 'Overview'
            ? (isAdmin ? 'Executive Dashboard' : accessRole === 'analyst' ? 'Analyst Dashboard' : 'Monitoring Dashboard')
            : item.label;
          return <button key={item.label} className={'nav-item ' + (page === item.label ? 'active' : '')}
            onClick={() => setPage(item.label)} title={collapsed ? itemLabel : undefined}>
            <Icon size={18} strokeWidth={1.85} />
            {!collapsed && <span>{itemLabel}</span>}
            {!collapsed && item.label === 'Alerts' && <b className="nav-count">{activeAlertCount}</b>}
            {collapsed && item.label === 'Alerts' && <i className="nav-dot" />}
          </button>;
        })}
      </nav>
      {!collapsed && <div className="sidebar-bottom">
        <div className="sidebar-status"><span className="pulse-dot" />{liveFeed ? 'Live monitoring active' : 'Feed paused'}</div>
        <button className="sidebar-profile profile-open" onClick={() => setPage('Profile')} title="Open profile">
          <div className="avatar avatar-orange">{apiRole === 'admin' ? 'AD' : 'SG'}</div>
          <div className="profile-copy"><strong>{apiEmail ? apiEmail.split('@')[0] : 'Risk Operations'}</strong><small>{apiRole ? apiRole.toUpperCase() : 'Demo workspace'}</small></div>
          <MoreHorizontal size={17} />
        </button>
        <div className="sidebar-footnote">SENTINEL GUARD <span>v1.0.0</span></div>
      </div>}
    </aside>

    <main className="main-panel">
      <header className="topbar">
        <div className="mobile-brand"><button className="icon-button" onClick={() => setCollapsed(!collapsed)}><Menu size={18} /></button><span>Sentinel Guard</span></div>
        <div className="top-filters">
          <div className="select-wrap"><Globe2 size={14} /><select aria-label="Region filter" value={region} onChange={event => setRegion(event.target.value)}>
            <option>All Regions</option><option>EU Payments</option><option>APAC Cards</option><option>NA Retail</option><option>ME Cards</option>
          </select><ChevronDown size={13} /></div>
          <div className="select-wrap"><CalendarDays size={14} /><select aria-label="Timeframe filter" value={timeframe} onChange={event => setTimeframe(event.target.value)}>
            <option>Last 24 hours</option><option>Last 7 days</option><option>Last 30 days</option>
          </select><ChevronDown size={13} /></div>
          <div className="select-wrap currency-select"><span className="currency-symbol">{currencySymbol(currency)}</span><select aria-label="Currency" value={currency} onChange={event => setCurrency(event.target.value)}>
            <option>USD</option><option>EUR</option><option>GBP</option><option>INR</option>
          </select><ChevronDown size={13} /></div>
        </div>
        <div className="topbar-right">
          <label className="global-search"><Search size={16} /><input value={search} onChange={event => setSearch(event.target.value)} placeholder="Search alerts, customers, IDs..." /><kbd>⌘ K</kbd></label>
          {isAdmin
            ? <button className={'live-pill ' + (liveFeed ? 'live-on' : 'live-off')} onClick={() => setLiveFeed(!liveFeed)} title="Toggle 15-second simulated transaction feed">
                <span className="pulse-dot" />{liveFeed ? 'Live Feed: ON' : 'Live Feed: OFF'}
              </button>
            : <span className={'live-pill ' + (liveFeed ? 'live-on' : 'live-off')} title="Live transaction feed status">
                <span className="pulse-dot" />{liveFeed ? 'Live Feed: ON' : 'Live Feed: OFF'}
              </span>}
          <div className="top-action-wrap">
            <button className="icon-button" onClick={() => { setExportOpen(!exportOpen); setNotificationsOpen(false); }} aria-label="Export data"><Download size={17} /></button>
            {exportOpen && <div className="floating-menu export-menu"><strong>Export current view</strong><button onClick={() => exportRows('csv')}> <FileText size={15} /> Download CSV</button><button onClick={() => exportRows('json')}><FileText size={15} /> Download JSON</button></div>}
          </div>
          <div className="top-action-wrap">
            <button className="icon-button notification-button" onClick={() => { setNotificationsOpen(!notificationsOpen); setNotificationSeen(true); setExportOpen(false); }} aria-label="Notifications">
              <Bell size={17} />{!notificationSeen && criticalCount > 0 && <i />}
            </button>
            {notificationsOpen && <div className="floating-menu notification-menu"><div className="floating-head"><strong>Critical signals</strong><span>{activeNotifications.length} new</span></div>
              {activeNotifications.length ? activeNotifications.map(item => <button className="notification-item" key={item.id} onClick={() => { setSelectedAlert(item); setNotificationsOpen(false); }}>
                <span className="notification-mark"><AlertOctagon size={15} /></span><span><b>{item.title}</b><small>{item.id} · {item.started}</small></span>
              </button>) : <p className="menu-empty">No priority notifications.</p>}
            </div>}
          </div>
          {isAdmin && <button className="icon-button" onClick={() => setSettingsOpen(true)} aria-label="Settings" title="Admin settings"><Settings size={17} /></button>}
          <button className="icon-button logout-topbar-button" onClick={disconnectApi} aria-label="Log out" title="Log out"><LogOut size={17} /></button>
          {canOperate && <button className="create-button" onClick={() => setCreateOpen(true)}><Plus size={16} />Create Alert</button>}
        </div>
      </header>

      <div className="workspace">
        {page === 'Overview' && <OverviewPage
          role={accessRole} alerts={pageAlerts} riskScore={riskScore} metricTotal={metricTotal}
          metricFlagged={metricFlagged} metricBlocked={metricBlocked} metricExposure={metricExposure}
          currency={currency} chartData={chartData} comparePeriods={comparePeriods}
          setComparePeriods={setComparePeriods} visibleLines={visibleLines} setVisibleLines={setVisibleLines}
          showFilters={showFilters} setShowFilters={setShowFilters} severityFilter={severityFilter}
          setSeverityFilter={setSeverityFilter} onSelect={setSelectedAlert} onViewAll={() => setPage('Alerts')}
        />}
        {page === 'Alerts' && <AlertsPage alerts={pageAlerts} showFilters={showFilters}
          setShowFilters={setShowFilters} severityFilter={severityFilter}
          setSeverityFilter={setSeverityFilter} onSelect={setSelectedAlert} />}
        {page === 'Transactions' && <TransactionsPage transactions={pageTransactions} currency={currency} />}
        {page === 'Fraud Detection' && <FraudDetectionPage riskScore={riskScore} alerts={alerts} rules={rules} setRules={setRules} editable={isAdmin} />}
        {page === 'Investigations' && <InvestigationsPage alerts={alerts} onSelect={setSelectedAlert} />}
        {page === 'Customers' && <CustomersPage alerts={alerts} />}
        {page === 'Merchants' && <MerchantsPage />}
        {page === 'Rules & Models' && <RulesPage rules={rules} setRules={setRules} apiToken={apiToken} pushToast={pushToast} />}
        {page === 'Reports' && <ReportsPage alerts={alerts} transactions={transactions} onExport={exportRows} />}
        {page === 'Compliance' && <CompliancePage />}
        {page === 'Profile' && <ProfilePage name={profileName} email={apiEmail} role={apiRole} connected={remoteMode} onLogout={disconnectApi} />}
        {page === 'Admin Panel' && apiRole === 'admin' && <AdminPage apiHealthy={apiHealthy} remoteMode={remoteMode} liveFeed={liveFeed} setLiveFeed={setLiveFeed} onSettings={() => setSettingsOpen(true)} />}
      </div>
      <footer className="page-footer"><span>© 2026 Sentinel Guard · Banking Fraud Intelligence</span><span><span className="footer-dot" /> {remoteMode ? 'Connected to fraud API' : 'Synthetic demonstration data'} · Use synthetic data only</span></footer>
    </main>

    {selectedAlert && <InvestigationDrawer alert={selectedAlert} role={accessRole} onClose={() => setSelectedAlert(null)} onAction={updateAlertStatus} />}
    {createOpen && <CreateAlertModal form={form} setForm={setForm} onClose={() => setCreateOpen(false)} onSubmit={createAlert} />}
    {settingsOpen && <SettingsModal email={apiEmail} setEmail={setApiEmail} password={apiPassword} setPassword={setApiPassword}
      connected={remoteMode} busy={apiBusy} error={apiError} onConnect={connectApi} onDisconnect={disconnectApi}
      apiHealthy={apiHealthy} onClose={() => { setSettingsOpen(false); setApiError(''); }} />}
    {toast && <div className="toast"><span><CheckCircle2 size={17} /></span>{toast}<button onClick={() => setToast('')}><X size={14} /></button></div>}
  </div>;
}

function PageHeading({ eyebrow = 'FRAUD OPERATIONS', title, subtitle, right }: {
  eyebrow?: string; title: string; subtitle: string; right?: React.ReactNode;
}) {
  return <div className="page-heading"><div><div className="eyebrow">{eyebrow}</div><div className="heading-title-row"><h1>{title}</h1><span className="live-status"><span className="pulse-dot" /> LIVE MONITORING</span></div><p>{subtitle}</p></div>{right && <div className="heading-actions">{right}</div>}</div>;
}

function OverviewPage(props: {
  role: AccessRole; alerts: AlertRecord[]; riskScore: number; metricTotal: number; metricFlagged: number; metricBlocked: number;
  metricExposure: number; currency: string; chartData: typeof chartSeed; comparePeriods: boolean;
  setComparePeriods: (value: boolean) => void;
  visibleLines: { suspicious: boolean; blocked: boolean; reviews: boolean; previous: boolean };
  setVisibleLines: (value: { suspicious: boolean; blocked: boolean; reviews: boolean; previous: boolean }) => void;
  showFilters: boolean; setShowFilters: (value: boolean) => void;
  severityFilter: string; setSeverityFilter: (value: string) => void;
  onSelect: (alert: AlertRecord) => void; onViewAll: () => void;
}) {
  return <>
    <PageHeading
      eyebrow={props.role === 'admin' ? 'ADMINISTRATION / RISK CONTROL' : props.role === 'analyst' ? 'ANALYST / OPERATIONS' : 'VIEWER / MONITORING'}
      title={props.role === 'admin' ? 'Executive Risk Dashboard' : props.role === 'analyst' ? 'Analyst Dashboard' : 'Monitoring Dashboard'}
      subtitle={props.role === 'admin'
        ? 'Full operational visibility across fraud risk, platform activity and control performance.'
        : props.role === 'analyst'
          ? 'Prioritise suspicious transactions, review alerts and manage investigation work.'
          : 'Read-only overview of transaction activity, fraud signals and operational outcomes.'}
      right={<span className="updated-label"><Activity size={14} /> Updated just now</span>}
    />
    <div className={'role-access-banner role-access-' + props.role}>
      <strong>{props.role === 'admin' ? 'Administrator access' : props.role === 'analyst' ? 'Analyst access' : 'Viewer access'}</strong>
      <span>{props.role === 'admin'
        ? 'Full access to fraud operations, rule configuration, workspace settings and administration.'
        : props.role === 'analyst'
          ? 'Operational access to review cases, update alert outcomes and prepare reports. Platform settings remain restricted.'
          : 'Read-only access to dashboards, transactions, alerts and reports. Changes and configuration are disabled.'}</span>
    </div>
    <div className="metric-grid">
      <MetricCard label="Transactions monitored" value={props.metricTotal.toLocaleString()} change="+12.8%" icon={<WalletCards size={18} />} tone="tone-blue" hint="vs previous period" />
      <MetricCard label="Suspicious activity" value={props.metricFlagged.toLocaleString()} change="+5.2%" icon={<ShieldAlert size={18} />} tone="tone-orange" hint="flagged for review" />
      <MetricCard label="Blocked transactions" value={props.metricBlocked.toLocaleString()} change="+3.4%" icon={<LockKeyhole size={18} />} tone="tone-charcoal" hint="prevented losses" />
      <MetricCard label="Fraud exposure" value={money(props.metricExposure * 1000000, props.currency)} change="-2.1%" icon={<TrendingUp size={18} />} tone="tone-teal" hint="estimated value at risk" />
    </div>

    <div className="overview-grid">
      <section className="panel health-panel">
        <div className="panel-heading"><div><h2>Risk Health Score</h2><p>Aggregate risk signals across active payment traffic</p></div><button className="text-link" onClick={() => document.getElementById('risk-breakdown')?.scrollIntoView({ behavior: 'smooth', block: 'center' })}>View details <ArrowUpRight size={14} /></button></div>
        <div className="health-content">
          <div className="gauge-column">
            <div className="gauge-ring" style={{ background: 'conic-gradient(#f97316 0% 72%, #edf0f4 72% 100%)' }}>
              <div className="gauge-inner"><span className="gauge-value">{props.riskScore.toLocaleString()}</span><span className="gauge-caption">RISK INDEX</span></div>
            </div>
            <div className="trend-chip"><ArrowUpRight size={13} /> +5.2% <span>vs last period</span></div>
            <div className="gauge-footnote"><span className="orange-dot" /> Elevated activity</div>
          </div>
          <div className="contributors" id="risk-breakdown">
            <div className="contributors-title">Top Contributors <span>Impact share</span></div>
            {[
              ['High-risk BIN range', 71, 'bar-orange'],
              ['Unusual velocity', 26, 'bar-amber'],
              ['Geo mismatch', 14, 'bar-soft'],
              ['Merchant anomaly', 13, 'bar-soft'],
              ['New device surge', 6, 'bar-muted']
            ].map(([label, value, color]) => <div className="contributor" key={label as string}>
              <div className="contributor-meta"><span>{label}</span><strong>{value}%</strong></div>
              <div className="progress-track"><div className={'progress-fill ' + color} style={{ width: value + '%' }} /></div>
            </div>)}
            <div className="contributors-note"><Sparkles size={13} /> Based on model and rule-engine signals</div>
          </div>
        </div>
      </section>

      <section className="panel trend-panel">
        <div className="panel-heading"><div><h2>Risk Trend Timeline</h2><p>Fraud signals and operational outcomes throughout the day</p></div><button className={'compare-button ' + (props.comparePeriods ? 'selected' : '')} onClick={() => props.setComparePeriods(!props.comparePeriods)}>
          <span className="compare-icon"><Activity size={13} /></span>Compare periods
        </button></div>
        <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%">
          <LineChart data={props.chartData} margin={{ top: 16, right: 10, left: -16, bottom: 0 }}>
            <CartesianGrid stroke="#edf0f3" vertical={false} strokeDasharray="3 4" />
            <XAxis dataKey="time" tickLine={false} axisLine={false} tick={{ fill: '#8792a0', fontSize: 11 }} dy={11} />
            <YAxis domain={[0, 320]} ticks={[0, 80, 160, 240, 320]} tickLine={false} axisLine={false} tick={{ fill: '#8792a0', fontSize: 10 }} />
            <Tooltip contentStyle={chartTooltipStyle} labelStyle={{ color: '#334155', fontWeight: 700, marginBottom: 6 }} />
            {props.comparePeriods && props.visibleLines.previous && <Line type="monotone" dataKey="previous" name="Previous period" stroke="#9ca3af" strokeWidth={2} strokeDasharray="5 5" dot={false} />}
            {props.visibleLines.suspicious && <Line type="monotone" dataKey="suspicious" name="Suspicious Flagged" stroke="#f97316" strokeWidth={2.8} dot={false} activeDot={{ r: 5, strokeWidth: 0 }} />}
            {props.visibleLines.blocked && <Line type="monotone" dataKey="blocked" name="Blocked" stroke="#111827" strokeWidth={2.4} dot={false} activeDot={{ r: 5, strokeWidth: 0 }} />}
            {props.visibleLines.reviews && <Line type="monotone" dataKey="reviews" name="Manual Reviews" stroke="#0d9488" strokeWidth={2.4} dot={false} activeDot={{ r: 5, strokeWidth: 0 }} />}
          </LineChart>
        </ResponsiveContainer></div>
        <div className="chart-legend">
          <button onClick={() => props.setVisibleLines({ ...props.visibleLines, suspicious: !props.visibleLines.suspicious })} className={props.visibleLines.suspicious ? '' : 'muted'}><i className="legend-line legend-orange" />Suspicious Flagged</button>
          <button onClick={() => props.setVisibleLines({ ...props.visibleLines, blocked: !props.visibleLines.blocked })} className={props.visibleLines.blocked ? '' : 'muted'}><i className="legend-line legend-dark" />Blocked</button>
          <button onClick={() => props.setVisibleLines({ ...props.visibleLines, reviews: !props.visibleLines.reviews })} className={props.visibleLines.reviews ? '' : 'muted'}><i className="legend-line legend-teal" />Manual Reviews</button>
          {props.comparePeriods && <button onClick={() => props.setVisibleLines({ ...props.visibleLines, previous: !props.visibleLines.previous })} className={props.visibleLines.previous ? '' : 'muted'}><i className="legend-line legend-dashed" />Previous period</button>}
        </div>
      </section>
    </div>

    <section className="panel alerts-panel">
      <div className="panel-heading alerts-heading"><div><div className="section-overline">PRIORITY QUEUE</div><h2>Top Alerts &amp; Incidents</h2><p>Review high-signal events that may require analyst action.</p></div>
        <div className="table-actions"><button className={'filter-button ' + (props.showFilters ? 'active' : '')} onClick={() => props.setShowFilters(!props.showFilters)}><Filter size={14} />Filters</button><button className="text-link" onClick={props.onViewAll}>View all alerts <ArrowUpRight size={14} /></button></div>
      </div>
      {props.showFilters && <SeverityFilters value={props.severityFilter} onChange={props.setSeverityFilter} />}
      <AlertsTable alerts={props.alerts.slice(0, 6)} onSelect={props.onSelect} />
      <div className="table-footer"><span>Showing <b>{Math.min(6, props.alerts.length)}</b> of <b>{props.alerts.length}</b> matching alerts</span><button onClick={props.onViewAll}>Open alert queue <ChevronRight size={14} /></button></div>
    </section>
  </>;
}

function SeverityFilters({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  return <div className="severity-filters">{['All', 'Critical', 'High', 'Medium', 'Resolved'].map(item =>
    <button key={item} onClick={() => onChange(item)} className={value === item ? 'chosen' : ''}>{item}</button>
  )}</div>;
}

function AlertsTable({ alerts, onSelect }: { alerts: AlertRecord[]; onSelect: (alert: AlertRecord) => void }) {
  return <div className="table-scroll"><table className="data-table"><thead><tr>
    <th>SEVERITY</th><th>ALERT</th><th>SEGMENT</th><th>STARTED</th><th>STATUS</th><th>OWNER</th><th />
  </tr></thead><tbody>
    {alerts.length ? alerts.map(alert => <tr key={alert.id} onClick={() => onSelect(alert)}>
      <td><SeverityTag severity={alert.severity} /></td>
      <td className="alert-cell"><strong>{alert.title}</strong><small>{alert.id}</small></td>
      <td><span className="segment-label">{alert.segment}</span></td>
      <td className="time-cell">{alert.started}</td>
      <td><StatusTag status={alert.status} /></td>
      <td><span className="owner-cell"><span className="owner-avatar">{alert.owner.split(' ').map(x => x[0]).slice(0, 2).join('')}</span>{alert.owner}</span></td>
      <td><button className="row-action" onClick={event => { event.stopPropagation(); onSelect(alert); }}>View details <ArrowUpRight size={12} /></button></td>
    </tr>) : <tr><td colSpan={7}><EmptyState title="No matching alerts" copy="Change the filters or search terms to see more incidents." /></td></tr>}
  </tbody></table></div>;
}

function AlertsPage({ alerts, showFilters, setShowFilters, severityFilter, setSeverityFilter, onSelect }: {
  alerts: AlertRecord[]; showFilters: boolean; setShowFilters: (value: boolean) => void;
  severityFilter: string; setSeverityFilter: (value: string) => void; onSelect: (alert: AlertRecord) => void;
}) {
  return <><PageHeading eyebrow="OPERATIONS / QUEUE" title="Alert Triage" subtitle="A prioritised queue of fraud signals, incidents and analyst decisions." right={<span className="queue-count">{alerts.length} matching alerts</span>} />
    <div className="metric-grid compact-metrics">
      <MetricCard label="Active alerts" value={String(alerts.filter(a => a.status !== 'Resolved').length)} change="+4.1%" icon={<Bell size={17} />} tone="tone-orange" hint="open queue" />
      <MetricCard label="Critical severity" value={String(alerts.filter(a => a.severity === 'Critical').length)} change="+1.8%" icon={<AlertOctagon size={17} />} tone="tone-red" hint="priority attention" />
      <MetricCard label="Investigating" value={String(alerts.filter(a => a.status === 'Investigating').length)} change="+2.4%" icon={<Search size={17} />} tone="tone-blue" hint="with an analyst" />
      <MetricCard label="Resolved" value={String(alerts.filter(a => a.status === 'Resolved').length)} change="+8.6%" icon={<CheckCircle2 size={17} />} tone="tone-teal" hint="closed incidents" />
    </div>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Alert queue</h2><p>Click any incident to open the investigation workspace.</p></div><button className="filter-button" onClick={() => setShowFilters(!showFilters)}><Filter size={14} />Filters</button></div>
      {showFilters && <SeverityFilters value={severityFilter} onChange={setSeverityFilter} />}
      <AlertsTable alerts={alerts} onSelect={onSelect} />
      <div className="table-footer"><span>Sorted by most recent activity</span><span>Demo incidents are session-local; connected alerts sync to the API.</span></div>
    </section>
  </>;
}

function TransactionsPage({ transactions, currency }: { transactions: TransactionRecord[]; currency: string }) {
  const [status, setStatus] = useState('All');
  const data = transactions.filter(row => status === 'All' || row.status === status);
  return <><PageHeading eyebrow="OPERATIONS / PAYMENTS" title="Transactions" subtitle="Monitor scored payments and the signals influencing each risk decision." right={<span className="updated-label"><Activity size={14} /> Stream updates every 15 sec</span>} />
    <div className="metric-grid compact-metrics">
      <MetricCard label="Processed today" value="28,491" change="+12.8%" icon={<CreditCard size={17} />} tone="tone-blue" hint="all channels" />
      <MetricCard label="Flagged for review" value="1,258" change="+5.2%" icon={<AlertTriangle size={17} />} tone="tone-orange" hint="risk above threshold" />
      <MetricCard label="Blocked" value="436" change="+3.4%" icon={<LockKeyhole size={17} />} tone="tone-charcoal" hint="prevented authorisations" />
      <MetricCard label="Approval rate" value="96.8%" change="+0.6%" icon={<CheckCircle2 size={17} />} tone="tone-teal" hint="rolling 24 hours" />
    </div>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Live transaction feed</h2><p>Newest payment activity appears at the top.</p></div><div className="segmented-tabs">{['All', 'Flagged', 'Blocked', 'Approved', 'Review'].map(s => <button key={s} onClick={() => setStatus(s)} className={status === s ? 'selected' : ''}>{s}</button>)}</div></div>
      <div className="table-scroll"><table className="data-table transactions-table"><thead><tr><th>TRANSACTION</th><th>CUSTOMER / ACCOUNT</th><th>MERCHANT</th><th>SEGMENT</th><th>AMOUNT</th><th>RISK SCORE</th><th>DECISION</th></tr></thead><tbody>
        {data.map(row => <tr key={row.id}><td className="mono-id">{row.id}</td><td><strong className="plain-strong">{row.customer}</strong><small className="subline">{row.time} · {row.channel}</small></td><td>{row.merchant}</td><td>{row.segment}</td><td className="money-cell">{money(row.amount, currency === 'USD' ? row.currency : currency)}</td><td><span className={'risk-score ' + (row.risk >= 85 ? 'risk-high' : row.risk >= 60 ? 'risk-medium' : 'risk-low')}>{row.risk}/100</span></td><td><span className={'decision-pill decision-' + row.status.toLowerCase()}>{row.status}</span></td></tr>)}
      </tbody></table>{!data.length && <EmptyState title="No transactions in this view" copy="Select a different decision filter." />}</div>
      <div className="table-footer"><span>{data.length} transactions in current feed</span><span>Amounts displayed in original transaction currency.</span></div>
    </section>
  </>;
}

function FraudDetectionPage({ riskScore, alerts, rules, setRules, editable }: {
  riskScore: number; alerts: AlertRecord[]; rules: typeof initialRules; setRules: React.Dispatch<React.SetStateAction<typeof initialRules>>; editable: boolean;
}) {
  const highRisk = alerts.filter(a => a.risk >= 80);
  return <><PageHeading eyebrow="INTELLIGENCE / DETECTION" title="Fraud Detection" subtitle="Understand the signals, rules and risk patterns driving the operational queue." />
    <div className="fraud-summary-grid">
      <div className="panel fraud-score-card"><span className="section-overline">CURRENT RISK INDEX</span><div className="fraud-score">{riskScore.toLocaleString()} <span className="score-up"><ArrowUpRight size={14} />5.2%</span></div><p>Elevated signal activity across monitored payment segments.</p><div className="fraud-score-scale"><span>Low</span><i /><span>Elevated</span><i /><span>Critical</span></div></div>
      <div className="panel signal-card"><div className="signal-heading"><span className="metric-icon tone-orange"><AlertTriangle size={17} /></span><span>High-risk alerts</span></div><strong>{highRisk.length}</strong><small>Current incidents scoring 80 or above</small></div>
      <div className="panel signal-card"><div className="signal-heading"><span className="metric-icon tone-teal"><ShieldCheck size={17} /></span><span>Active detection rules</span></div><strong>{rules.filter(r => r.enabled).length}/{rules.length}</strong><small>Rules currently applied to payment events</small></div>
    </div>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Top risk signals</h2><p>Largest contributors to the active detection profile.</p></div><span className="subtle-count">5 detection families</span></div>
      <div className="signal-list">{[['High-risk BIN range','71%','orange'],['Unusual transaction velocity','26%','amber'],['Geo-location mismatch','14%','amber'],['Merchant anomaly score','13%','teal'],['New device surge','6%','muted']].map(([label,value,tone]) => <div className="signal-row" key={label}><div className="signal-row-title"><strong>{label}</strong><span>{value} impact</span></div><div className="progress-track"><div className={'progress-fill bar-' + tone} style={{ width: value }} /></div></div>)}</div>
    </section>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Detection controls</h2><p>Toggle individual rules for this demonstration workspace.</p></div><span className="subtle-count">Local demo controls</span></div>
      <div className="rule-list">{rules.map((rule,index) => <div className="rule-row" key={rule.name}><div className="rule-symbol"><ShieldAlert size={16} /></div><div className="rule-copy"><strong>{rule.name}</strong><span>{rule.description}</span></div><span className="rule-hit">{rule.hits} hits</span>{editable
        ? <button className={'switch ' + (rule.enabled ? 'on' : '')} aria-label={'Toggle ' + rule.name} onClick={() => setRules(current => current.map((r,i) => i === index ? { ...r, enabled: !r.enabled } : r))}><i /></button>
        : <span className="subtle-count">Admin managed</span>}</div>)}</div>
    </section>
  </>;
}

function InvestigationsPage({ alerts, onSelect }: { alerts: AlertRecord[]; onSelect: (alert: AlertRecord) => void }) {
  const cases = alerts.filter(a => a.status === 'Investigating' || a.status === 'Pending Review');
  return <><PageHeading eyebrow="OPERATIONS / CASE MANAGEMENT" title="Investigations" subtitle="Track analyst ownership, case priority and evidence review." right={<span className="queue-count">{cases.length} open cases</span>} />
    <div className="metric-grid compact-metrics"><MetricCard label="Open investigations" value={String(cases.length)} change="+2" icon={<Search size={17} />} tone="tone-orange" hint="awaiting disposition" /><MetricCard label="Critical cases" value={String(cases.filter(a => a.severity === 'Critical').length)} change="+1" icon={<AlertOctagon size={17} />} tone="tone-red" hint="highest priority" /><MetricCard label="Assigned analysts" value="8" change="+1" icon={<Users size={17} />} tone="tone-blue" hint="active team" /><MetricCard label="Avg. resolution time" value="42 min" change="-8.4%" icon={<Clock3 size={17} />} tone="tone-teal" hint="rolling week" /></div>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Investigation workbench</h2><p>Open a case to inspect signals and update its disposition.</p></div></div><AlertsTable alerts={cases} onSelect={onSelect} /></section>
  </>;
}

function CustomersPage({ alerts }: { alerts: AlertRecord[] }) {
  const customers = [
    ['Olivia Bennett','CUS-10284','AU Cards','Sydney, AU','84 / 100','Elevated'],
    ['Daniel Tan','CUS-10822','APAC Cards','Singapore, SG','94 / 100','Critical'],
    ['Mei Lin','CUS-11058','AS Cards','Hong Kong, HK','81 / 100','Elevated'],
    ['Arjun Rao','CUS-11421','APAC Cards','Bengaluru, IN','57 / 100','Moderate'],
    ['Eva Schmidt','CUS-11760','EU Payments','Frankfurt, DE','97 / 100','Critical']
  ];
  return <><PageHeading eyebrow="CUSTOMER INTELLIGENCE" title="Customers" subtitle="Customer profiles and risk context linked to the current incident queue." />
    <div className="metric-grid compact-metrics"><MetricCard label="Profiles monitored" value="128,420" change="+4.8%" icon={<Users size={17} />} tone="tone-blue" hint="active profiles" /><MetricCard label="Elevated risk" value={String(alerts.filter(a => a.risk > 70).length)} change="+2.2%" icon={<ShieldAlert size={17} />} tone="tone-orange" hint="linked to open alerts" /><MetricCard label="Step-up reviews" value="342" change="+1.1%" icon={<LockKeyhole size={17} />} tone="tone-charcoal" hint="additional verification" /><MetricCard label="Profile health" value="98.4%" change="+0.3%" icon={<CheckCircle2 size={17} />} tone="tone-teal" hint="data completeness" /></div>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Priority customer profiles</h2><p>Illustrative customer records; real data appears after API authentication.</p></div><span className="subtle-count">Synthetic profiles</span></div><div className="table-scroll"><table className="data-table"><thead><tr><th>CUSTOMER</th><th>PROFILE ID</th><th>SEGMENT</th><th>LOCATION</th><th>RISK SCORE</th><th>RISK BAND</th></tr></thead><tbody>{customers.map(row=><tr key={row[1]}><td><strong className="plain-strong">{row[0]}</strong></td><td className="mono-id">{row[1]}</td><td>{row[2]}</td><td>{row[3]}</td><td><span className={'risk-score ' + (row[4].startsWith('9') ? 'risk-high' : 'risk-medium')}>{row[4]}</span></td><td><span className={'decision-pill ' + (row[5] === 'Critical' ? 'decision-blocked' : 'decision-review')}>{row[5]}</span></td></tr>)}</tbody></table></div></section>
  </>;
}

function MerchantsPage() {
  const rows = [
    ['Harbour Digital Goods','MRC-0482','Online retail','AU','Elevated','3.8%'],
    ['Pacific Travel Network','MRC-0216','Travel services','SG','Critical','6.1%'],
    ['Emirates Retail Group','MRC-0661','General retail','AE','Low','0.4%'],
    ['AsiaPay Mobile','MRC-0815','Digital payments','HK','Elevated','2.9%'],
    ['Metro Commerce','MRC-0328','Marketplace','IN','Moderate','1.6%']
  ];
  return <><PageHeading eyebrow="MERCHANT INTELLIGENCE" title="Merchants" subtitle="Monitor merchant-level fraud concentration and anomaly patterns." />
    <div className="metric-grid compact-metrics"><MetricCard label="Active merchants" value="8,412" change="+6.2%" icon={<Store size={17} />} tone="tone-blue" hint="across all regions" /><MetricCard label="Elevated merchant risk" value="126" change="+3.8%" icon={<AlertTriangle size={17} />} tone="tone-orange" hint="requires monitoring" /><MetricCard label="Merchant disputes" value="0.42%" change="-0.2%" icon={<CircleAlert size={17} />} tone="tone-charcoal" hint="current dispute rate" /><MetricCard label="Trusted merchants" value="96.4%" change="+0.8%" icon={<ShieldCheck size={17} />} tone="tone-teal" hint="within expected range" /></div>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Merchant risk register</h2><p>Illustrative merchant portfolio and anomaly indicators.</p></div></div><div className="table-scroll"><table className="data-table"><thead><tr><th>MERCHANT</th><th>MERCHANT ID</th><th>CATEGORY</th><th>REGION</th><th>RISK BAND</th><th>DECLINE RATE</th></tr></thead><tbody>{rows.map(row=><tr key={row[1]}><td><strong className="plain-strong">{row[0]}</strong></td><td className="mono-id">{row[1]}</td><td>{row[2]}</td><td>{row[3]}</td><td><span className={'decision-pill ' + (row[4] === 'Critical' ? 'decision-blocked' : row[4] === 'Low' ? 'decision-approved' : 'decision-review')}>{row[4]}</span></td><td>{row[5]}</td></tr>)}</tbody></table></div></section>
  </>;
}

function RulesPage({ rules, setRules, apiToken, pushToast }: {
  rules: typeof initialRules; setRules: React.Dispatch<React.SetStateAction<typeof initialRules>>;
  apiToken: string; pushToast: (message: string) => void;
}) {
  const [modelInfo, setModelInfo] = useState<Record<string, unknown> | null>(null);
  const [modelLoading, setModelLoading] = useState(false);
  async function loadModel() {
    if (!apiToken) { pushToast('Connect the fraud API to load model metadata.'); return; }
    setModelLoading(true);
    try { setModelInfo(await fraudApi.modelInfo(apiToken)); pushToast('Active model metadata loaded.'); }
    catch (error) { pushToast(apiErrorMessage(error)); }
    finally { setModelLoading(false); }
  }
  return <><PageHeading eyebrow="GOVERNANCE / CONFIGURATION" title="Rules & Models" subtitle="Manage detection controls and inspect model governance metadata." right={<button className="outline-button" onClick={loadModel}><Activity size={14} />{modelLoading ? 'Loading…' : 'Refresh model info'}</button>} />
    <div className="model-card-grid"><div className="panel model-card"><div className="model-card-top"><span className="model-icon"><Sparkles size={18} /></span><span className="model-status"><i /> ACTIVE MODEL</span></div><div className="model-name">XGBoost Fraud Classifier</div><p>Supervised transaction risk model with calibrated fraud probability and policy-based risk tiers.</p><div className="model-facts"><div><span>Model family</span><strong>{String(modelInfo?.model_type || 'Gradient boosting')}</strong></div><div><span>Version</span><strong>{String(modelInfo?.model_id || 'synthetic-v1.0')}</strong></div><div><span>Decision threshold</span><strong>{modelInfo?.threshold ? String(modelInfo.threshold) : '0.50'}</strong></div></div></div><div className="panel model-card"><div className="model-card-top"><span className="model-icon teal-model"><Gauge size={18} /></span><span className="model-status"><i /> GOVERNANCE</span></div><div className="model-name">Model health &amp; monitoring</div><p>Review prediction stability, drift status and feature contribution before promoting a model.</p><div className="model-facts"><div><span>Feature inputs</span><strong>{String(modelInfo?.feature_count || '14')}</strong></div><div><span>Monitoring</span><strong>Drift checks</strong></div><div><span>Explainability</span><strong>SHAP + rules</strong></div></div></div></div>
    {modelInfo && <section className="panel model-info"><div className="panel-heading"><div><h2>Connected model metadata</h2><p>Returned by the authenticated FastAPI model registry endpoint.</p></div></div><pre>{JSON.stringify(modelInfo, null, 2)}</pre></section>}
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Fraud detection rules</h2><p>Enable or pause rule checks in this demo workspace.</p></div><span className="subtle-count">{rules.filter(r=>r.enabled).length} active</span></div><div className="rule-list">{rules.map((rule,index)=><div className="rule-row" key={rule.name}><div className="rule-symbol"><ShieldAlert size={16} /></div><div className="rule-copy"><strong>{rule.name}</strong><span>{rule.description}</span></div><span className="rule-severity">{rule.severity}</span><span className="rule-hit">{rule.hits} hits</span><button className={'switch ' + (rule.enabled ? 'on' : '')} onClick={()=>{setRules(current=>current.map((r,i)=>i===index?{...r,enabled:!r.enabled}:r));pushToast(rule.name + (rule.enabled ? ' paused in demo.' : ' enabled in demo.'));}} aria-label={'Toggle '+rule.name}><i /></button></div>)}</div></section>
  </>;
}

function ReportsPage({ alerts, transactions, onExport }: { alerts: AlertRecord[]; transactions: TransactionRecord[]; onExport: (format: 'csv'|'json') => void }) {
  return <><PageHeading eyebrow="INSIGHTS / REPORTING" title="Reports" subtitle="Prepare operational summaries and export current incident data." />
    <div className="report-card-grid"><div className="panel report-card"><div className="report-icon report-orange"><FileText size={20}/></div><strong>Alert operations report</strong><p>Current incidents with severity, status, analyst ownership and risk contribution.</p><div className="report-meta"><span>{alerts.length} records</span><span>CSV / JSON</span></div><div className="report-actions"><button className="outline-button" onClick={()=>onExport('csv')}><Download size={14}/>Export CSV</button><button className="outline-button" onClick={()=>onExport('json')}><Download size={14}/>Export JSON</button></div></div><div className="panel report-card"><div className="report-icon report-teal"><Activity size={20}/></div><strong>Transaction monitoring snapshot</strong><p>Live feed summary for transaction velocity, risk outcomes and channel mix.</p><div className="report-meta"><span>{transactions.length} records</span><span>Demo workspace</span></div><div className="report-actions"><button className="outline-button" onClick={()=>onExport('csv')}><Download size={14}/>Export current alerts</button></div></div><div className="panel report-card"><div className="report-icon report-dark"><ShieldCheck size={20}/></div><strong>Model governance brief</strong><p>Model version, configured rules, decision thresholds and monitoring state.</p><div className="report-meta"><span>On demand</span><span>Metadata</span></div><div className="report-actions"><span className="report-coming">Connect API for model metadata</span></div></div></div>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Report activity</h2><p>Exports are generated in your browser from the current table state.</p></div></div><div className="report-activity-row"><span className="report-activity-icon"><CheckCircle2 size={16}/></span><span><strong>Alert queue snapshot ready</strong><small>Uses the active search, region and severity filters.</small></span><span className="report-activity-date">Available now</span></div></section>
  </>;
}

function CompliancePage() {
  const checks = [
    ['Access governance','Role-based user access and analyst permissions','Configured'],
    ['Audit traceability','Alert updates record an action and update timestamp','Configured'],
    ['Data minimisation','Card references are masked in the case drawer','Configured'],
    ['Model oversight','Model registry and drift status available through API','API dependent'],
    ['Customer data safety','Demo records are synthetic and not production account data','Demo control']
  ];
  return <><PageHeading eyebrow="GOVERNANCE / ASSURANCE" title="Compliance" subtitle="A control-room view of operational safeguards and monitoring readiness." />
    <div className="compliance-banner"><div className="compliance-shield"><ShieldCheck size={25}/></div><div><strong>Operational controls overview</strong><p>These checks describe the project demonstration posture. They are not a certification or regulatory attestation.</p></div><span className="compliance-pill">DEMO REVIEW</span></div>
    <section className="panel page-table-panel"><div className="panel-heading"><div><h2>Control register</h2><p>Review the controls represented in this project experience.</p></div></div><div className="compliance-list">{checks.map(([title,desc,status])=><div className="compliance-row" key={title}><span className="compliance-check"><Check size={14}/></span><span className="compliance-copy"><strong>{title}</strong><small>{desc}</small></span><span className="compliance-state">{status}</span></div>)}</div></section>
  </>;
}

function AdminPage({ apiHealthy, remoteMode, liveFeed, setLiveFeed, onSettings }: {
  apiHealthy: boolean; remoteMode: boolean; liveFeed: boolean; setLiveFeed: (value: boolean) => void; onSettings: () => void;
}) {
  return <><PageHeading eyebrow="ADMINISTRATION / WORKSPACE" title="Admin Panel" subtitle="Workspace health, simulation controls and integration configuration." />
    <div className="admin-status-grid"><div className="panel admin-status-card"><span className="admin-status-icon"><Activity size={18}/></span><span className="admin-status-label">Fraud API health</span><strong>{apiHealthy ? 'Reachable' : 'Not connected'}</strong><small>{apiHealthy ? 'Health endpoint responded successfully.' : 'API may be sleeping or unavailable.'}</small><i className={apiHealthy?'good':''}/></div><div className="panel admin-status-card"><span className="admin-status-icon"><ShieldCheck size={18}/></span><span className="admin-status-label">Data mode</span><strong>{remoteMode ? 'Connected API' : 'Synthetic demo'}</strong><small>{remoteMode ? 'Authenticated API data is loaded.' : 'Local browser state powers the demo.'}</small></div><div className="panel admin-status-card"><span className="admin-status-icon"><Zap size={18}/></span><span className="admin-status-label">Live event simulator</span><strong>{liveFeed ? 'Running' : 'Paused'}</strong><small>Simulated event interval: 15 seconds.</small></div></div>
    <section className="panel admin-controls"><div className="panel-heading"><div><h2>Workspace controls</h2><p>Manage the current browser session.</p></div></div><div className="admin-control-row"><div><strong>Live transaction simulation</strong><span>Inject a demo transaction every 15 seconds. High-risk events add a local alert.</span></div><button className={'switch '+(liveFeed?'on':'')} onClick={()=>setLiveFeed(!liveFeed)} aria-label="Toggle live simulator"><i/></button></div><div className="admin-control-row"><div><strong>API connection</strong><span>Authenticate against the existing SentinelGuard FastAPI backend.</span></div><button className="outline-button" onClick={onSettings}><Settings size={14}/>Configure API</button></div><div className="admin-control-row"><div><strong>Data handling</strong><span>Use synthetic customer and transaction data for project demonstrations only.</span></div><span className="safe-chip"><ShieldCheck size={13}/>Synthetic data only</span></div></section>
  </>;
}


function AdminLoginPage() {
  const [selectedRole, setSelectedRole] = useState<'admin' | 'analyst' | 'viewer'>('admin');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function signIn(event: React.FormEvent) {
    event.preventDefault(); setBusy(true); setError('');
    try {
      const session = await fraudApi.login(email.trim(), password);
      if (!['admin','analyst','viewer'].includes(session.role.toLowerCase())) throw new Error('This account role is not supported.');
      if (session.role.toLowerCase() !== selectedRole) throw new Error('This account does not match the selected ' + selectedRole.charAt(0).toUpperCase() + selectedRole.slice(1) + ' role.');
      sessionStorage.setItem('sg-token', session.access_token);
      sessionStorage.setItem('sg-email', session.email);
      sessionStorage.setItem('sg-role', session.role.toLowerCase());
      sessionStorage.setItem('sg-name', session.email.split('@')[0]);
      window.location.href = '/';
    } catch (e) { setError(apiErrorMessage(e)); }
    finally { setBusy(false); }
  }
  return <main className="admin-login-shell"><section className="admin-login-card"><div className="admin-login-brand"><span><Shield size={23}/></span><div><strong>Sentinel Guard</strong><small>SECURE ACCOUNT ACCESS</small></div></div><div className="login-role-tabs" role="tablist" aria-label="Choose account role"><button type="button" role="tab" aria-selected={selectedRole==='admin'} className={selectedRole==='admin'?'active':''} onClick={()=>{setSelectedRole('admin');setError('');}}><Shield size={15}/>Admin</button><button type="button" role="tab" aria-selected={selectedRole==='analyst'} className={selectedRole==='analyst'?'active':''} onClick={()=>{setSelectedRole('analyst');setError('');}}><Search size={15}/>Analyst</button><button type="button" role="tab" aria-selected={selectedRole==='viewer'} className={selectedRole==='viewer'?'active':''} onClick={()=>{setSelectedRole('viewer');setError('');}}><Activity size={15}/>Viewer</button></div><div className="admin-login-heading"><span>WELCOME TO SENTINELGUARD</span><h1>Sign in to your account</h1><p>Admin, Analyst and Viewer users can sign in using their assigned account credentials.</p></div><form onSubmit={signIn} className="admin-login-form"><label>Email address<input type="email" value={email} onChange={e=>setEmail(e.target.value)} autoComplete="username" required/></label><label>Password<div className="password-input-wrap"><input type={showPassword ? 'text' : 'password'} value={password} onChange={e=>setPassword(e.target.value)} autoComplete="current-password" placeholder="Enter your password" required/><button type="button" className="password-visibility-button" onClick={()=>setShowPassword(value=>!value)} aria-label={showPassword ? 'Hide password' : 'Show password'} aria-pressed={showPassword} title={showPassword ? 'Hide password' : 'Show password'}>{showPassword ? <EyeOff size={17}/> : <Eye size={17}/>}</button></div></label>{error&&<div className="api-error"><AlertTriangle size={14}/>{error}</div>}<button className="create-button admin-login-submit" disabled={busy}>{busy?'Signing in…':'Sign in to SentinelGuard'}</button></form><div className="admin-login-note"><LockKeyhole size={14}/> Access is verified by the SentinelGuard backend. Your dashboard access is determined by your assigned account role.</div><a className="admin-back-link" href="/">← Back to Command Center</a></section></main>;
}

function ProfilePage({name,email,role,connected,onLogout}:{name:string;email:string;role:string;connected:boolean;onLogout:()=>void}) {
  return <><PageHeading eyebrow="ACCOUNT / PROFILE" title="My Profile" subtitle="Account identity, access role and session controls."/><section className="panel profile-panel"><div className="profile-hero"><div className="profile-avatar-large">{role==='admin'?'AD':'SG'}</div><div><h2>{name || 'SentinelGuard User'}</h2><p>{email || 'Not signed in'}</p><span className="profile-role-pill">{role ? role.toUpperCase() : 'DEMO WORKSPACE'}</span></div></div><div className="profile-details"><div><span>Account email</span><strong>{email || 'Not connected'}</strong></div><div><span>Access role</span><strong>{role ? role.toUpperCase() : 'DEMO'}</strong></div><div><span>API session</span><strong>{connected ? 'Connected' : 'Not authenticated'}</strong></div><div><span>Workspace</span><strong>SentinelGuard Command Center</strong></div></div><div className="profile-actions"><button className="danger-outline" onClick={onLogout}>Log out</button></div></section></>;
}

function InvestigationDrawer({ alert, role, onClose, onAction }: {
  alert: AlertRecord; role: AccessRole; onClose: () => void; onAction: (alert: AlertRecord, status: AlertStatus) => void;
}) {
  return <div className="drawer-backdrop" onMouseDown={event=>{if(event.target===event.currentTarget)onClose();}}>
    <aside className="case-drawer">
      <div className="drawer-top"><div><span className="section-overline">CASE INVESTIGATION</span><strong>{alert.id}</strong></div><button className="icon-button" onClick={onClose}><X size={18}/></button></div>
      <div className="drawer-scroll">
        <div className="case-title-row"><SeverityTag severity={alert.severity}/><StatusTag status={alert.status}/></div>
        <h2 className="case-title">{alert.title}</h2>
        <div className="case-meta"><span><Clock3 size={13}/>{alert.started}</span><span><Globe2 size={13}/>{alert.segment}</span></div>
        <div className="drawer-risk-card"><div><span>Risk score contribution</span><strong>{alert.risk}<small>/100</small></strong><em>{alert.risk >= 90 ? 'Critical signal' : alert.risk >= 75 ? 'Elevated signal' : 'Moderate signal'}</em></div><div className="drawer-risk-meter"><div style={{width:alert.risk+'%'}}/></div></div>
        <div className="drawer-section"><div className="drawer-section-title">CUSTOMER &amp; PAYMENT</div><div className="detail-grid"><div><span>Customer</span><strong>{alert.customer}</strong></div><div><span>Card number</span><strong className="mono-value">{alert.card}</strong></div><div><span>Merchant</span><strong>{alert.merchant}</strong></div><div><span>Transaction value</span><strong>{alert.amount ? money(alert.amount,alert.currency) : 'Not linked'}</strong></div><div><span>Assigned owner</span><strong>{alert.owner}</strong></div><div><span>Payment segment</span><strong>{alert.segment}</strong></div></div></div>
        <div className="drawer-section"><div className="drawer-section-title">LOCATION &amp; DEVICE SIGNALS</div><div className="location-compare"><div className="location-point"><span>ORIGIN</span><strong><MapPin size={14}/>{alert.origin}</strong></div><div className="location-arrow"><ArrowUpRight size={17}/></div><div className="location-point"><span>OBSERVED ACTIVITY</span><strong><MapPin size={14}/>{alert.destination}</strong></div></div><p className="location-note">{alert.details}</p><div className="signal-chip-row"><span><Globe2 size={12}/> Location review</span><span><CreditCard size={12}/> Card masked</span><span><ShieldAlert size={12}/> Risk signal</span></div></div>
        <div className="drawer-section"><div className="drawer-section-title">EVENT TIMELINE</div><div className="event-timeline">{(alert.history || []).map((item,index)=><div className="timeline-event" key={item.timestamp + item.title}><i className={'event-dot ' + (index===0?'orange-event':'teal-event')}/><div><strong>{item.title}</strong><span>{item.timestamp} · {item.actor}</span></div></div>)}<div className="timeline-event"><i className="event-dot orange-event"/><div><strong>Risk signal detected</strong><span>{alert.started} · Automated monitoring</span></div></div><div className="timeline-event"><i className="event-dot blue-event"/><div><strong>Alert added to review queue</strong><span>System generated · {alert.id}</span></div></div><div className="timeline-event"><i className="event-dot teal-event"/><div><strong>Analyst review available</strong><span>Awaiting next operational action</span></div></div></div></div>
        <div className="drawer-section"><div className="drawer-section-title">ANALYST NOTE</div><div className="analyst-note"><FileText size={15}/><span>Preserve the transaction context and verify the customer before marking this incident resolved.</span></div></div>
      </div>
      {role !== 'viewer' && <div className="drawer-actions">
        <div className="drawer-actions-label">CASE ACTIONS</div>
        <div className="drawer-action-grid">
          {role === 'admin' && <button className="freeze-action" disabled={alert.status==='Card Frozen'||alert.status==='Resolved'} onClick={()=>onAction(alert,'Card Frozen')}><LockKeyhole size={15}/>Freeze Card</button>}
          <button className="resolve-action" disabled={alert.status==='Resolved'} onClick={()=>onAction(alert,'Resolved')}><CheckCircle2 size={15}/>Approve / Resolve</button>
          <button className="escalate-action" disabled={alert.status==='Investigating'||alert.status==='Resolved'} onClick={()=>onAction(alert,'Investigating')}><ArrowUpRight size={15}/>Escalate to Analyst</button>
        </div>
        <small>{role === 'admin' ? 'Administrator actions: card control, case resolution and escalation.' : 'Analyst actions: case resolution and escalation. Card controls are administrator-only.'}</small>
      </div>}
      {role === 'viewer' && <div className="drawer-actions"><div className="drawer-actions-label">READ-ONLY VIEW</div><small>This account can inspect case details but cannot change alert status or take operational action.</small></div>}
    </aside>
  </div>;
}

function CreateAlertModal({ form, setForm, onClose, onSubmit }: {
  form: { title:string; segment:string; severity:Severity; owner:string };
  setForm: React.Dispatch<React.SetStateAction<{ title:string; segment:string; severity:Severity; owner:string }>>;
  onClose:()=>void; onSubmit:()=>void;
}) {
  return <div className="modal-backdrop" onMouseDown={event=>{if(event.target===event.currentTarget)onClose();}}>
    <section className="modal-card create-modal"><div className="modal-heading"><div><span className="section-overline">MANUAL INCIDENT</span><h2>Create Alert</h2><p>Add an operational incident to the current queue.</p></div><button className="icon-button" onClick={onClose}><X size={18}/></button></div>
      <form onSubmit={event=>{event.preventDefault();onSubmit();}} className="modal-form">
        <label>Alert title<input autoFocus value={form.title} onChange={event=>setForm(current=>({...current,title:event.target.value}))} placeholder="Describe the suspicious activity" maxLength={160} required/></label>
        <div className="form-row"><label>Segment<select value={form.segment} onChange={event=>setForm(current=>({...current,segment:event.target.value}))}><option>APAC Cards</option><option>AU Cards</option><option>AS Cards</option><option>EU Payments</option><option>NA Retail</option><option>ME Cards</option></select></label><label>Severity<select value={form.severity} onChange={event=>setForm(current=>({...current,severity:event.target.value as Severity}))}><option>Critical</option><option>High</option><option>Medium</option></select></label></div>
        <label>Assigned owner<select value={form.owner} onChange={event=>setForm(current=>({...current,owner:event.target.value}))}><option>Emily Wang</option><option>John Lee</option><option>Amina Hassan</option><option>Mike Chen</option><option>Sara Lee</option><option>Unassigned</option></select></label>
        <div className="form-hint"><Shield size={14}/>This creates a synthetic incident for the current demo session. Live manual-alert persistence requires the backend POST /alerts route.</div>
        <div className="modal-actions"><button type="button" className="outline-button" onClick={onClose}>Cancel</button><button type="submit" className="create-button"><Plus size={15}/>Create incident</button></div>
      </form>
    </section>
  </div>;
}

function SettingsModal({ email,setEmail,password,setPassword,connected,busy,error,onConnect,onDisconnect,apiHealthy,onClose }: {
  email:string; setEmail:(v:string)=>void; password:string; setPassword:(v:string)=>void;
  connected:boolean; busy:boolean; error:string; onConnect:()=>void; onDisconnect:()=>void; apiHealthy:boolean; onClose:()=>void;
}) {
  return <div className="modal-backdrop" onMouseDown={event=>{if(event.target===event.currentTarget)onClose();}}>
    <section className="modal-card settings-modal"><div className="modal-heading"><div><span className="section-overline">INTEGRATION SETTINGS</span><h2>Workspace connection</h2><p>Connect this interface to the existing SentinelGuard FastAPI service.</p></div><button className="icon-button" onClick={onClose}><X size={18}/></button></div>
      <div className="connection-summary"><span className={'connection-indicator '+(apiHealthy?'connected':'')}/><div><strong>{apiHealthy?'API health endpoint reachable':'API health not confirmed'}</strong><small>{fraudApi.baseUrl}</small></div><span className="connection-mode">{connected?'AUTHENTICATED':'DEMO MODE'}</span></div>
      {connected ? <div className="connected-state"><CheckCircle2 size={22}/><strong>API session connected</strong><span>Signed in as {email}. Overview, alerts, transactions and model metadata can load from the backend.</span><div className="modal-actions"><button className="outline-button" onClick={onClose}>Close</button><button className="danger-outline" onClick={onDisconnect}>Disconnect API</button></div></div>
      : <form className="modal-form" onSubmit={event=>{event.preventDefault();onConnect();}}><label>Account email<input value={email} type="email" onChange={event=>setEmail(event.target.value)} placeholder="analyst@your-bank.com" required/></label><label>Password<input value={password} type="password" onChange={event=>setPassword(event.target.value)} placeholder="Enter your API account password" required/></label>{error&&<div className="api-error"><AlertTriangle size={14}/>{error}</div>}<div className="form-hint"><LockKeyhole size={14}/>Credentials are sent only to the configured fraud API. The access token remains in this browser session.</div><div className="modal-actions"><button type="button" className="outline-button" onClick={onClose}>Cancel</button><button type="submit" className="create-button" disabled={busy}>{busy?'Connecting…':'Connect API'}</button></div></form>}
      <div className="settings-footnote">API mapping: /analytics/summary · /analytics/trends · /alerts · /transactions · /model/info</div>
    </section>
  </div>;
}

export default App;
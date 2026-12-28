/**
 * Scopit - Main App Component
 */
import React, { Suspense, lazy } from 'react';
import { Routes, Route, Navigate, Outlet, createBrowserRouter, createRoutesFromElements, RouterProvider } from 'react-router-dom';
import { ConfigProvider, Spin, App as AntdApp } from 'antd';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useAuthStore } from '@/stores/authStore';
import { antdTheme, colors } from '@/styles/theme';
import BackendWarmupGate from '@/components/common/BackendWarmupGate';
import RouteErrorPage from '@/components/common/RouteErrorPage';
import '@/styles/global.css';

// Lazy load pages
const LandingPage = lazy(() => import('@/pages/public/LandingPage'));
const LoginPage = lazy(() => import('@/pages/auth/LoginPage'));
const RegisterPage = lazy(() => import('@/pages/auth/RegisterPage'));
const ForgotPasswordPage = lazy(() => import('@/pages/auth/ForgotPasswordPage'));
const ResetPasswordPage = lazy(() => import('@/pages/auth/ResetPasswordPage'));
const OAuthCallbackPage = lazy(() => import('@/pages/auth/OAuthCallbackPage'));

const AppLayout = lazy(() => import('@/components/layout/AppLayout'));
const DashboardPage = lazy(() => import('@/pages/app/DashboardPage'));
const EstimatesListPage = lazy(() => import('@/pages/app/estimates/EstimatesListPage'));
const EstimateDetailPage = lazy(() => import('@/pages/app/estimates/EstimateDetailPage'));
const EstimateEditorPage = lazy(() => import('@/pages/app/estimates/EstimateEditorPage'));
const InvoicesListPage = lazy(() => import('@/pages/app/invoices/InvoicesListPage'));
const InvoiceDetailPage = lazy(() => import('@/pages/app/invoices/InvoiceDetailPage'));
const InvoiceEditorPage = lazy(() => import('@/pages/app/invoices/InvoiceEditorPage'));
const CustomersListPage = lazy(() => import('@/pages/app/customers/CustomersListPage'));
const CustomerDetailPage = lazy(() => import('@/pages/app/customers/CustomerDetailPage'));
const LineItemsListPage = lazy(() => import('@/pages/app/line_items/LineItemsListPage'));
const SettingsPage = lazy(() => import('@/pages/app/settings/SettingsPage'));
const ToolsPage = lazy(() => import('@/pages/app/tools/ToolsPage'));
const ToolWrapper = lazy(() => import('@/pages/app/tools/ToolWrapper'));
const CabinetToolPage = lazy(() => import('@/pages/app/tools/cabinet/CabinetToolPage'));
const BathroomToolPage = lazy(() => import('@/pages/app/tools/bathroom/BathroomToolPage'));
const SignInPersonPage = lazy(() => import('@/pages/app/SignInPersonPage'));

// Public pages (no auth)
const SignPage = lazy(() => import('@/pages/public/SignPage'));
const KioskSigningPage = lazy(() => import('@/pages/public/KioskSigningPage'));
const PackingDemoPage = lazy(() => import('@/pages/public/PackingDemoPage'));
const PackingCalculatorPage = lazy(() => import('@/pages/public/PackingCalculatorPage'));
const PackOutEstimatePage = lazy(() => import('@/pages/public/PackOutEstimatePage'));
const InsurancePackingEstimatePage = lazy(() => import('@/pages/public/InsurancePackingEstimatePage'));
const PackingReportPage = lazy(() => import('@/pages/public/PackingReportPage'));
const XactimatePackingEstimatePage = lazy(() => import('@/pages/public/XactimatePackingEstimatePage'));
const WaterDamageContentsEstimatePage = lazy(() => import('@/pages/public/WaterDamageContentsEstimatePage'));
const FireDamageContentsEstimatePage = lazy(() => import('@/pages/public/FireDamageContentsEstimatePage'));
const InPersonContractSigningPage = lazy(() => import('@/pages/public/InPersonContractSigningPage'));
const KitchenCabinetEstimatePage = lazy(() => import('@/pages/public/KitchenCabinetEstimatePage'));
const BathroomEstimatePage = lazy(() => import('@/pages/public/BathroomEstimatePage'));
const PackingLeadFormPage = lazy(() => import('@/pages/public/PackingLeadFormPage'));
const PackingLeadVerifyPage = lazy(() => import('@/pages/public/PackingLeadVerifyPage'));
const PackingLeadResultPage = lazy(() => import('@/pages/public/PackingLeadResultPage'));
const PrivacyPolicyPage = lazy(() => import('@/pages/public/PrivacyPolicyPage'));
const TermsPage = lazy(() => import('@/pages/public/TermsPage'));
const GuidesIndexPage = lazy(() => import('@/pages/public/guides/GuidesIndexPage'));
const GuidePage = lazy(() => import('@/pages/public/guides/GuidePage'));
const NotFoundPage = lazy(() => import('@/pages/public/NotFoundPage'));

// Admin pages (Superuser only)
const AdminLayout = lazy(() => import('@/components/layout/AdminLayout'));
const AdminDashboardPage = lazy(() => import('@/pages/admin/AdminDashboardPage'));
const AdminUsersPage = lazy(() => import('@/pages/admin/AdminUsersPage'));
const AdminUserDetailPage = lazy(() => import('@/pages/admin/AdminUserDetailPage'));
const AdminAnalyticsPage = lazy(() => import('@/pages/admin/AdminAnalyticsPage'));
const AdminInquiriesPage = lazy(() => import('@/pages/admin/AdminInquiriesPage'));

// Create QueryClient
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5 minutes
      retry: 1,
    },
  },
});

// Loading fallback
const LoadingFallback = () => (
  <div
    style={{
      height: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: colors.bgLight,
    }}
  >
    <Spin size="large" />
  </div>
);

// Holds the routes that call the API on render until the backend answers. A
// layout route stays mounted while the user moves between its children, so
// the gate checks once per visit to this group, not on every navigation. Its
// own Suspense catches lazy pages loading inside it, so they don't unmount the
// gate (and re-run its check) by suspending up to the boundary above the router.
const WarmupGateLayout: React.FC = () => (
  <BackendWarmupGate>
    <Suspense fallback={<LoadingFallback />}>
      <Outlet />
    </Suspense>
  </BackendWarmupGate>
);

// Protected Route wrapper
const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuthStore();

  if (isLoading) {
    return <LoadingFallback />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
};

// Public Route wrapper (redirect if authenticated)
const PublicRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuthStore();

  if (isLoading) {
    return <LoadingFallback />;
  }

  if (isAuthenticated) {
    return <Navigate to="/app/dashboard" replace />;
  }

  return <>{children}</>;
};

// Admin Route wrapper (Superuser only)
const AdminRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading, user } = useAuthStore();

  if (isLoading) {
    return <LoadingFallback />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  // Check if user is superuser
  if (!user?.isSuperuser) {
    return <Navigate to="/app/dashboard" replace />;
  }

  return <>{children}</>;
};

// createBrowserRouter (data router) is required for useBlocker, used by tools
// like the Packing Estimator to warn on navigation away from unsaved changes.
const router = createBrowserRouter(
  createRoutesFromElements(
    // Pathless root route: its errorElement catches whatever any page throws,
    // including a lazy chunk that a tab from before the last deploy can no
    // longer fetch, and replaces React Router's bare default error screen.
    <Route errorElement={<RouteErrorPage />}>
      {/* Public content pages. They are prerendered at build time and need
          nothing from the API, so they stay outside the warmup gate: a cold
          backend must never replace their content with a spinner (for
          visitors or for crawlers that run JS). */}
      <Route path="/" element={<LandingPage />} />
      <Route path="/in-person-contract-signing" element={<InPersonContractSigningPage />} />
      <Route path="/kitchen-cabinet-estimate" element={<KitchenCabinetEstimatePage />} />
      <Route path="/bathroom-estimate" element={<BathroomEstimatePage />} />
      <Route path="/packing-calculator" element={<PackingCalculatorPage />} />
      <Route path="/pack-out-estimate" element={<PackOutEstimatePage />} />
      <Route path="/insurance-packing-estimate" element={<InsurancePackingEstimatePage />} />
      <Route path="/packing-report" element={<PackingReportPage />} />
      <Route path="/xactimate-packing-estimate" element={<XactimatePackingEstimatePage />} />
      <Route path="/water-damage-contents-estimate" element={<WaterDamageContentsEstimatePage />} />
      <Route path="/fire-damage-contents-estimate" element={<FireDamageContentsEstimatePage />} />
      {/* The lead form only calls the API on submit, by which time the
          start-up nudge in main.tsx has woken the backend. */}
      <Route path="/packing-estimate" element={<PackingLeadFormPage />} />
      <Route path="/privacy" element={<PrivacyPolicyPage />} />
      <Route path="/terms" element={<TermsPage />} />
      {/* Guides: one Markdown file per guide in src/content/guides/ */}
      <Route path="/guides" element={<GuidesIndexPage />} />
      <Route path="/guides/page/:page" element={<GuidesIndexPage />} />
      <Route path="/guides/:slug" element={<GuidePage />} />

      {/* Everything below talks to the API as soon as it renders, so it waits
          behind the warmup gate. */}
      <Route element={<WarmupGateLayout />}>
        {/* Auth Routes */}
        <Route
          path="/login"
          element={
            <PublicRoute>
              <LoginPage />
            </PublicRoute>
          }
        />
        <Route
          path="/register"
          element={
            <PublicRoute>
              <RegisterPage />
            </PublicRoute>
          }
        />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />
        <Route path="/auth/callback" element={<OAuthCallbackPage />} />

        {/* Public E-Sign Page (no auth required) */}
        <Route path="/sign/:token" element={<SignPage />} />
        {/* In-person signing, the signer's part: runs on a kiosk token, no sign-in */}
        <Route path="/sign-in-person/kiosk" element={<KioskSigningPage />} />

        {/* Public Packing Estimator Demo (loads its sample rooms from the API) */}
        <Route path="/demo/packing" element={<PackingDemoPage />} />

        {/* Packing estimate token links (private, per customer) */}
        <Route path="/packing-estimate/verify/:token" element={<PackingLeadVerifyPage />} />
        <Route path="/packing-estimate/result/:token" element={<PackingLeadResultPage />} />

        {/* Protected App Routes */}
        <Route
          path="/app"
          element={
            <ProtectedRoute>
              <AppLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="/app/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />

          {/* Estimates */}
          <Route path="estimates" element={<EstimatesListPage />} />
          <Route path="estimates/new" element={<EstimateEditorPage />} />
          <Route path="estimates/:id" element={<EstimateDetailPage />} />
          <Route path="estimates/:id/edit" element={<EstimateEditorPage />} />

          {/* Invoices */}
          <Route path="invoices" element={<InvoicesListPage />} />
          <Route path="invoices/new" element={<InvoiceEditorPage />} />
          <Route path="invoices/:id" element={<InvoiceDetailPage />} />
          <Route path="invoices/:id/edit" element={<InvoiceEditorPage />} />

          {/* Customers */}
          <Route path="customers" element={<CustomersListPage />} />
          <Route path="customers/:id" element={<CustomerDetailPage />} />

          {/* Line Items */}
          <Route path="line-items" element={<LineItemsListPage />} />

          {/* Tools */}
          <Route path="tools" element={<ToolsPage />} />
          <Route path="tools/packing/:sessionId" element={<ToolWrapper />} />
          <Route path="tools/cabinet_estimate/products" element={<CabinetToolPage page="products" />} />
          <Route path="tools/cabinet_estimate/prices" element={<CabinetToolPage page="prices" />} />
          <Route path="tools/cabinet_estimate/:id" element={<CabinetToolPage page="estimate" />} />
          <Route path="tools/bathroom_estimate/products" element={<BathroomToolPage page="products" />} />
          <Route path="tools/bathroom_estimate/prices" element={<BathroomToolPage page="prices" />} />
          <Route path="tools/bathroom_estimate/:id" element={<BathroomToolPage page="estimate" />} />
          <Route path="tools/:toolId" element={<ToolWrapper />} />
          <Route path="sign-in-person" element={<SignInPersonPage />} />

          {/* Settings */}
          <Route path="settings/*" element={<SettingsPage />} />
        </Route>

        {/* Admin Routes (Superuser only) */}
        <Route
          path="/admin"
          element={
            <AdminRoute>
              <AdminLayout />
            </AdminRoute>
          }
        >
          <Route index element={<Navigate to="/admin/dashboard" replace />} />
          <Route path="dashboard" element={<AdminDashboardPage />} />
          <Route path="users" element={<AdminUsersPage />} />
          <Route path="users/:id" element={<AdminUserDetailPage />} />
          <Route path="inquiries" element={<AdminInquiriesPage />} />
          <Route path="analytics" element={<AdminAnalyticsPage />} />
        </Route>
      </Route>

      {/* 404 - render a real noindex not-found page instead of redirecting
          to "/" (which produced a soft-404 for unknown URLs) */}
      <Route path="*" element={<NotFoundPage />} />
    </Route>,
  ),
);

const App: React.FC = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <ConfigProvider theme={antdTheme}>
        <AntdApp>
          <Suspense fallback={<LoadingFallback />}>
            <RouterProvider router={router} />
          </Suspense>
        </AntdApp>
      </ConfigProvider>
    </QueryClientProvider>
  );
};

export default App;

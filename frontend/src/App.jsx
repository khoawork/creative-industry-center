import { Suspense } from "react";
import { Outlet, Route, Routes } from "react-router-dom";
import routes, { AdminLogin, adminRoute } from "./routes";
import Header from "./layout/Header";
import Footer from "./layout/Footer";
import AdminLoading from "./components/Admin/AdminLoading";
import { SiteSettingsProvider } from "./context/SiteSettingsContext";
import { AuthProvider } from "./context/AuthContext";

const forumRoute = routes.find(({ name }) => name === "forum");
const ForumPage = forumRoute.page;
const publicRoutes = routes.filter((route) => route !== forumRoute);

function PublicPageLoading() {
  return (
    <div role="status" className="flex flex-1 items-center justify-center p-6 text-sm text-muted">
      Đang tải trang…
    </div>
  );
}

function App() {
  return (
    <Routes>
      <Route
        path={forumRoute.path}
        element={
          <Suspense fallback={<PublicPageLoading />}>
            <ForumPage />
          </Suspense>
        }
      />
      <Route
        element={
          <SiteSettingsProvider>
            <div className="booking-shell min-h-screen flex flex-col">
              <Header />
              <Suspense fallback={<PublicPageLoading />}>
                <Outlet />
              </Suspense>
              <Footer />
            </div>
          </SiteSettingsProvider>
        }
      >
        {publicRoutes.map(({ path, page: Page }) => (
          <Route key={path} path={path} element={<Page />} />
        ))}
      </Route>
      <Route
        element={
          <AuthProvider>
            <Suspense fallback={<AdminLoading />}>
              <Outlet />
            </Suspense>
          </AuthProvider>
        }
      >
        <Route path="/admin/login" element={<AdminLogin />} />
        <Route path={adminRoute.path} element={adminRoute.element}>
          {adminRoute.children.map((childLayout, idx) => (
            <Route
              key={`admin-layout-${idx}`}
              element={<SiteSettingsProvider>{childLayout.element}</SiteSettingsProvider>}
            >
              {childLayout.children?.map((route) =>
                route.index ? (
                  <Route key="admin-index" index element={route.element} />
                ) : (
                  <Route key={route.path} path={route.path} element={route.element} />
                )
              )}
            </Route>
          ))}
        </Route>
      </Route>
    </Routes>
  );
}

export default App;

import { lazy, Suspense } from "react";
import { Navigate } from "react-router-dom";
import HomePage from "../pages/Home/Home";
import AdminLoading from "../components/Admin/AdminLoading.jsx";
import {
  adminItemsById,
  adminModules,
} from "../config/Admin/adminNavigation.js";
import { adminRoot } from "../config/Admin/adminPaths.js";
import {
  adminDemoUser,
  adminUnreadCount,
} from "../data/Admin/adminDashboardData.js";

const AboutPage = lazy(() => import("../pages/AboutPage.jsx"));
const EventActive = lazy(() => import("../pages/eventActivePage.jsx"));
const FounderStory = lazy(() => import("../pages/founder-story.jsx"));
const FounderDetailPage = lazy(() => import("../pages/founder-detail.jsx"));
const ProjectsPage = lazy(() => import("../pages/Projects/index.jsx"));
const RecordHolder = lazy(() => import("../pages/RecordHolder/RecordHolder.jsx"));
const ContactPage = lazy(() => import("../pages/ContactPage.jsx"));
const AwardsPage = lazy(() => import("../pages/AwardsPage.jsx"));
const ForumPage = lazy(() => import("../pages/ForumPage.jsx"));
const TrainingPage = lazy(() => import("../pages/Training/index.jsx"));

const AdminLayout = lazy(() => import("../layout/Admin/AdminLayout.jsx"));
const AdminDashboard = lazy(() => import("../pages/Admin/AdminDashboard.jsx"));
const AdminModulePlaceholder = lazy(
  () => import("../pages/Admin/AdminModulePlaceholder.jsx"),
);
const AdminNotFound = lazy(() => import("../pages/Admin/AdminNotFound.jsx"));
const AdminContact = lazy(() => import("../pages/Admin/AdminContact.jsx"));
const AdminHome = lazy(() => import("../pages/Admin/AdminHome.jsx"));
const FounderAdminPanel = lazy(
  () => import("../components/Admin/Founder/FounderAdminPanel.jsx"),
);
const AdminNavigation = lazy(
  () => import("../pages/Admin/AdminNavigation.jsx"),
);
const AdminCatalog = lazy(() => import("../pages/Admin/AdminCatalog.jsx"));
const AdminAwardPage = lazy(() => import("../pages/Admin/AdminAwardPage.jsx"));
const AdminAbout = lazy(() => import("../pages/Admin/AdminAbout.jsx"));
const AdminEvents = lazy(() => import("../pages/Admin/AdminEvents.jsx"));
const AdminProjects = lazy(() => import("../pages/Admin/AdminProjects.jsx"));
const AdminTraining = lazy(() => import("../pages/Admin/AdminTraining.jsx"));
const AdminLogoFooter = lazy(
  () => import("../pages/Admin/AdminLogoFooter.jsx"),
);
const AdminRecordPage = lazy(() => import("../pages/Admin/AdminRecordPage.jsx"));
const AdminFormsPage = lazy(() => import("../pages/Admin/AdminFormsPage.jsx"));
const AdminUsers = lazy(() => import("../pages/Admin/AdminUsers.jsx"));
const AdminActivities = lazy(() => import("../pages/Admin/AdminActivities.jsx"));
const AdminForum = lazy(() => import("../pages/Admin/AdminForum.jsx"));
export const AdminLogin = lazy(() => import("../pages/Admin/AdminLogin.jsx"));
const ProtectedRoute = lazy(() => import("../components/Admin/ProtectedRoute.jsx"));

/* oxlint-enable react/only-export-components */

export const routes = [
  { path: "/", name: "home", page: HomePage },
  { path: "/introduce", name: "introduce", page: AboutPage },
  { path: "/about", name: "about", page: AboutPage },
  { path: "/founder", name: "founder", page: FounderStory },
  { path: "/founder/:id", name: "founder-detail", page: FounderDetailPage },
  { path: "/chuyen-nha-sang-nghiep", name: "founder-vn", page: FounderStory },
  { path: "/chuyen-nha-sang-nghiep/:id", name: "founder-detail-vn", page: FounderDetailPage },
  { path: "/projects", name: "projects", page: ProjectsPage },
  { path: "/contact", name: "contact", page: ContactPage },
  { path: "/awards", name: "awards", page: AwardsPage },
  { path: "/events", name: "events", page: EventActive },
  { path: "/records", name: "records", page: RecordHolder },
  { path: "/trainings", name: "training", page: TrainingPage },
  { path: "/forum", name: "forum", page: ForumPage },
];

export const adminRoute = {
  path: adminRoot,
  element: (
    <Suspense fallback={<AdminLoading />}>
      <ProtectedRoute />
    </Suspense>
  ),
  children: [
    {
      element: <AdminLayout user={adminDemoUser} unreadCount={adminUnreadCount} />,
      children: [
        { index: true, element: <AdminDashboard /> },
        ...adminModules.map((item) => ({
          path: item.path.slice(adminRoot.length + 1),
          element: (() => {
            switch (item.id) {
              case "contact":
                return <AdminContact />;
              case "home":
                return <AdminHome />;
              case "stories":
                return <FounderAdminPanel />;
              case "projects":
                return <AdminProjects />;
              case "events":
                return <AdminEvents />;
              case "training":
                return <AdminTraining />;
              case "navigation":
                return <AdminNavigation />;
              case "awards":
                return <AdminAwardPage />;
              case "records":
                return <AdminRecordPage />;
              case "logo & footer":
                return <AdminLogoFooter />;
              case "about":
                return <AdminAbout />;
              case "catalog":
                return <AdminCatalog />;
              case "forms":
                return <AdminFormsPage />;
              case "users":
                return <AdminUsers />;
              case "activities":
                return <AdminActivities />;
              case "forum":
                return <AdminForum />;
              default:
                return ["events", "awards"].includes(item.id) ? (
                  <AdminCatalog defaultTab={item.id} />
                ) : (
                  <AdminModulePlaceholder item={item} />
                );
            }
          })(),
        })),
        {
          path: "users",
          element: <AdminUsers />,
        },
        {
          path: "activities",
          element: <AdminActivities />,
        },
        {
          path: "forum",
          element: <AdminForum />,
        },
        {
          path: "forms",
          element: <AdminFormsPage />,
        },
        {
          path: "catalog",
          element: <AdminCatalog />,
        },
        {
          path: "messages",
          element: <Navigate to={adminItemsById.contact.path} replace />,
        },
        { path: "*", element: <AdminNotFound /> },
      ],
    },
  ],
};

export default routes;

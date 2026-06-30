import { createBrowserRouter } from "react-router-dom";
import AppShell from "./AppShell";
import { AuthGuard } from "./AuthGuard";

import LoginPage from "@/pages/LoginPage";
import HomeMapPage from "@/pages/HomeMapPage";
import ReportIssuePage from "@/pages/ReportIssuePage";
import IssueDetailPage from "@/pages/IssueDetailPage";
import MyIssuesPage from "@/pages/MyIssuesPage";
import AuthorityDashboardPage from "@/pages/AuthorityDashboardPage";
import AnalyticsPage from "@/pages/AnalyticsPage";
import CommunityPage from "@/pages/CommunityPage";
import SettingsPage from "@/pages/SettingsPage";

export const router = createBrowserRouter([
  { path: "/login", element: <LoginPage /> },
  {
    element: <AuthGuard />,
    children: [
      {
        element: <AppShell />,
        children: [
          { path: "/", element: <HomeMapPage /> },
          { path: "/report", element: <ReportIssuePage /> },
          { path: "/issues/:issueId", element: <IssueDetailPage /> },
          { path: "/my-issues", element: <MyIssuesPage /> },
          { path: "/dashboard", element: <AuthorityDashboardPage /> },
          { path: "/analytics", element: <AnalyticsPage /> },
          { path: "/communities/:communityId", element: <CommunityPage /> },
          { path: "/settings", element: <SettingsPage /> },
        ],
      },
    ],
  },
]);

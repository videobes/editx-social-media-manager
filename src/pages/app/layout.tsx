import "@/style/global.css";

import { useTranslation } from "react-i18next";
import { Suspense, useEffect } from "react";
import { Link, Navigate, Outlet, useLocation } from "react-router-dom";

import ContentWrapper from "@/components/layout/containers/content-wrapper";
import Header from "@/components/layout/containers/header";
import Main from "@/components/layout/containers/main";
import ThemeConfiguration from "@/components/layout/containers/theme-configuration";
import LeftMenu from "@/components/layout/menu/left-menu";
import MenuBackdrop from "@/components/layout/menu/menu-backdrop";
import { useAuth } from "@/contexts/AuthContext";
import Loading from "@/pages/loading";

export default function AppLayout() {
  const { t } = useTranslation();
  const { loading, isAuthenticated, user } = useAuth();
  const { pathname, search } = useLocation();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname, search]);

  if (loading) return <Loading />;
  if (!isAuthenticated) return <Navigate to="/auth/sign-in" replace />;

  return (
    <>
      <Header />
      <LeftMenu />
      <Main>
        <ContentWrapper>
          <nav aria-label="Integrations" className="flex gap-4">
            <Link to="/workspace">{t("homologation.workspace")}</Link>
            <Link to="/connected-accounts">{t("integrations.accounts")}</Link>
            <Link to="/editorial-calendar">{t("editorial.title")}</Link>
            {user?.is_general_admin && <Link to="/admin">{t("homologation.admin")}</Link>}
          </nav>
          <Suspense fallback={<Loading />}>
            <Outlet />
          </Suspense>
        </ContentWrapper>
      </Main>
      <ThemeConfiguration />
      <MenuBackdrop />
    </>
  );
}

import axios from "axios";
import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link, Navigate } from "react-router-dom";
import { Alert, Button, Paper, Stack, Typography } from "@mui/material";
import { useAuth } from "@/contexts/AuthContext";

interface Overview {
  companies: { id: number; name: string; members: number }[];
  users: { id: number; name: string; email: string; company: string | null; is_general_admin: boolean;
    pending_verification: boolean; homologation_role: string | null }[];
  automations: { sympla_events: number; editorial_drafts: number };
  smtp_configured: boolean;
  registration_enabled: boolean;
}

export default function AdminOverview() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const [overview, setOverview] = useState<Overview>();
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (!user?.is_general_admin) return;
    const controller = new AbortController();
    axios.get<Overview>("/admin/overview", { signal: controller.signal }).then(({ data }) => setOverview(data))
      .catch(() => { if (!controller.signal.aborted) setFailed(true); });
    return () => controller.abort();
  }, [user?.is_general_admin]);

  if (!user?.is_general_admin) return <Navigate to="/workspace" replace />;

  return (
    <Stack spacing={2}>
      <Typography variant="h1">{t("homologation.admin")}</Typography>
      <Button component={Link} to="/admin/api-integrations" variant="contained" sx={{ alignSelf: "start" }}>
        {t("integrations.title")}
      </Button>
      {failed && <Alert severity="error">{t("integrations.error")}</Alert>}
      {overview && (
        <>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h2">{t("homologation.companies")}</Typography>
            {overview.companies.map((company) => <Typography key={company.id}>{company.name} · {t("homologation.members", { count: company.members })}</Typography>)}
          </Paper>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h2">{t("homologation.users")}</Typography>
            {overview.users.map((account) => <Typography key={account.id}>
              {account.name} · {account.email} · {t(account.is_general_admin ? "homologation.admin" : "homologation.client")}
              {account.company && ` · ${account.company}`}
              {account.homologation_role && ` · ${t("homologation.provisioned")}`}
              {account.pending_verification && ` · ${t("homologation.verificationPending")}`}
            </Typography>)}
          </Paper>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h2">{t("homologation.automations")}</Typography>
            <Typography>{t("homologation.sympla")}: {overview.automations.sympla_events}</Typography>
            <Typography>{t("editorial.title")}: {overview.automations.editorial_drafts}</Typography>
            <Typography>SMTP · {t(overview.smtp_configured ? "integrations.configured" : "integrations.missing")}</Typography>
            <Typography>{t(overview.registration_enabled ? "homologation.registrationOpen" : "homologation.registrationClosed")}</Typography>
          </Paper>
        </>
      )}
    </Stack>
  );
}

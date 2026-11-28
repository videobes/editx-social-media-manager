import axios from "axios";
import { FormEvent, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Navigate } from "react-router-dom";
import { Alert, Button, Chip, MenuItem, Paper, Stack, TextField, Typography } from "@mui/material";
import { useAuth } from "@/contexts/AuthContext";

interface Integration {
  provider: string;
  name: string;
  portal: string;
  redirect_uri: string | null;
  fields: string[];
  permissions: string[];
  configured: boolean;
  approval: string;
  connectivity: string | null;
  checked_at: string | null;
  implementation: string;
}

const approvals = ["not_started", "testing", "submitted", "approved", "rejected"];

function Platform({ app, refresh }: { app: Integration; refresh: () => Promise<void> }) {
  const { t } = useTranslation();
  const [feedback, setFeedback] = useState("");
  const [busy, setBusy] = useState(false);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    setBusy(true);
    try {
      await axios.put(`/integrations/admin/${app.provider}`, Object.fromEntries(new FormData(form)));
      form.reset();
      await refresh();
      setFeedback("saved");
    } catch {
      setFeedback("error");
    } finally {
      setBusy(false);
    }
  }

  async function test() {
    setBusy(true);
    try {
      const { data } = await axios.post<{ connectivity: string }>(`/integrations/admin/${app.provider}/test`);
      await refresh();
      setFeedback(data.connectivity);
    } catch {
      setFeedback("error");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Paper sx={{ p: 3 }}>
      <Stack component="form" spacing={2} onSubmit={save} autoComplete="off">
        <Typography variant="h2">{app.name}</Typography>
        <Button href={app.portal} target="_blank" rel="noreferrer" sx={{ alignSelf: "start" }}>{t("integrations.portal")}</Button>
        <Typography>{t(`integrations.instructions.${app.provider}`)}</Typography>
        {app.permissions.length > 0 && <Typography component="p">{t("integrations.permissions")} {app.permissions.join(", ")}</Typography>}
        <Stack direction="row" spacing={1} flexWrap="wrap">
          <Chip label={t(`integrations.${app.configured ? "configured" : "missing"}`)} />
          <Chip label={t(`integrations.${app.implementation}`)} />
          {app.connectivity && <Chip label={t(`integrations.${app.connectivity}`)} />}
        </Stack>
        {app.checked_at && <Typography variant="body2">{t("integrations.checked")} {app.checked_at} UTC</Typography>}
        {app.redirect_uri && <TextField label="Redirect URI" value={app.redirect_uri} slotProps={{ input: { readOnly: true } }} />}
        {app.redirect_uri && <Button onClick={() => {
          void navigator.clipboard.writeText(app.redirect_uri ?? "").then(() => setFeedback("copied"), () => setFeedback("error"));
        }}>{t("integrations.copy")}</Button>}
        {app.fields.map((field) => (
          <TextField key={field} name={field} label={t(`integrations.${field}`)} type="password"
            autoComplete="new-password" required={!app.configured && (field !== "configuration_id" || app.provider === "facebook")} />
        ))}
        <TextField select key={app.approval} name="approval" label={t("integrations.approval")} defaultValue={app.approval}>
          {approvals.map((value) => <MenuItem key={value} value={value}>{t(`integrations.${value}`)}</MenuItem>)}
        </TextField>
        <Stack direction="row" spacing={2}>
          <Button type="submit" variant="contained" disabled={busy}>{t("integrations.save")}</Button>
          <Button type="button" onClick={() => void test()} disabled={busy}>{t("integrations.test")}</Button>
        </Stack>
        {feedback && <Alert severity={feedback === "error" ? "error" : "info"}>{t(`integrations.${feedback}`)}</Alert>}
      </Stack>
    </Paper>
  );
}

export default function ApiIntegrations() {
  const { t } = useTranslation();
  const { user, loading } = useAuth();
  const [apps, setApps] = useState<Integration[]>([]);
  const [error, setError] = useState(false);

  async function refresh() {
    const { data } = await axios.get<{ apps: Integration[] }>("/integrations/admin");
    setApps(data.apps);
  }
  useEffect(() => {
    if (user?.is_general_admin) void refresh().catch(() => setError(true));
  }, [user?.is_general_admin]);

  if (loading) return null;
  if (!user?.is_general_admin) return <Navigate to="/404" replace />;
  return (
    <Stack spacing={2}>
      <Typography variant="h1">{t("integrations.title")}</Typography>
      <Typography>{t("integrations.secretNote")}</Typography>
      {error && <Alert severity="error">{t("integrations.error")}</Alert>}
      <Stack direction="row" spacing={2} flexWrap="wrap">
        <Button href="/auth/privacy-policy">{t("integrations.privacy")}</Button>
        <Button href="/auth/terms-and-conditions">{t("integrations.terms")}</Button>
        <Button href="/data-deletion">{t("integrations.deletion")}</Button>
      </Stack>
      {apps.map((app) => <Platform key={app.provider} app={app} refresh={refresh} />)}
    </Stack>
  );
}

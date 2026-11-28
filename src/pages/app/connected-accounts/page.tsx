import axios from "axios";
import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { useSearchParams } from "react-router-dom";
import { Alert, Button, Paper, Stack, Typography } from "@mui/material";
import GoogleLocations from "./google-locations";

const providers: Record<string, string> = {
  x: "X", linkedin: "LinkedIn", youtube: "YouTube", "google-business": "Google Maps / Google Business Profile",
  instagram: "Instagram", facebook: "Facebook",
};

interface Account {
  id: number;
  provider: string;
  changed_at: string;
}

export default function ConnectedAccounts() {
  const { t } = useTranslation();
  const [params] = useSearchParams();
  const [data, setData] = useState<{ accounts: Account[]; providers: string[] }>({ accounts: [], providers: [] });
  const [error, setError] = useState(false);

  async function refresh() {
    const response = await axios.get<typeof data>("/integrations/accounts");
    setData(response.data);
  }
  useEffect(() => { void refresh().catch(() => setError(true)); }, []);

  async function connect(provider: string) {
    try {
      const { data: result } = await axios.post<{ url: string }>(`/integrations/${provider}/start`);
      window.location.assign(result.url);
    } catch {
      setError(true);
    }
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h1">{t("integrations.accounts")}</Typography>
      {(error || params.get("result") === "failed") && <Alert severity="error">{t("integrations.error")}</Alert>}
      {params.get("result") === "connected" && <Alert severity="success">{t("integrations.connected")}</Alert>}
      {data.providers.map((provider) => <Button key={provider} variant="outlined" onClick={() => void connect(provider)}>
        {t("integrations.connect")} {providers[provider]}
      </Button>)}
      {data.providers.length === 0 && <Typography>{t("integrations.noProviders")}</Typography>}
      {data.accounts.map((account) => (
        <Paper key={account.id} sx={{ p: 2 }}>
          <Stack direction="row" spacing={2} alignItems="center">
            <Typography>{providers[account.provider]} #{account.id}</Typography>
            <Button onClick={() => void connect(account.provider)}>{t("integrations.reconnect")}</Button>
            <Button color="error" onClick={() => void axios.delete(`/integrations/accounts/${account.id}`)
              .then(refresh).catch(() => setError(true))}>{t("integrations.disconnect")}</Button>
          </Stack>
          {account.provider === "google-business" && <GoogleLocations accountId={account.id} />}
        </Paper>
      ))}
    </Stack>
  );
}

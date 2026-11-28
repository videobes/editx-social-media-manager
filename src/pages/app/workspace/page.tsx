import axios from "axios";
import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import { Alert, Button, Paper, Stack, Typography } from "@mui/material";

export default function Workspace() {
  const { t } = useTranslation();
  const [company, setCompany] = useState<{ id: number; name: string } | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    axios.get<{ company: typeof company }>("/workspace", { signal: controller.signal }).then(({ data }) => setCompany(data.company))
      .catch(() => { if (!controller.signal.aborted) setFailed(true); });
    return () => controller.abort();
  }, []);

  return (
    <Stack spacing={2}>
      <Typography variant="h1">{company?.name ?? t("homologation.workspace")}</Typography>
      {failed && <Alert severity="error">{t("integrations.error")}</Alert>}
      <Paper sx={{ p: 3 }}>
        <Stack direction="row" spacing={2} flexWrap="wrap">
          <Button component={Link} to="/edit-art">{t("edit-art.title")}</Button>
          <Button component={Link} to="/editorial-calendar">{t("editorial.title")}</Button>
          <Button component={Link} to="/connected-accounts">{t("integrations.accounts")}</Button>
        </Stack>
      </Paper>
    </Stack>
  );
}

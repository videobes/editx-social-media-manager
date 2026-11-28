import axios from "axios";
import { FormEvent, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Alert, Button, MenuItem, Paper, Stack, TextField, Typography } from "@mui/material";

interface Draft {
  id: number;
  state: string;
  scheduled_at?: string;
  payload: { kind: string; summary: string; title: string };
}
interface Template { id: number; name: string }
interface Event { id: string; title: string; starts_at: string; release: string }

const types = ["STANDARD", "PHOTO", "EVENT", "OFFER"];

export default function EditorialCalendar() {
  const { t, i18n } = useTranslation();
  const [items, setItems] = useState<Draft[]>([]);
  const [templates, setTemplates] = useState<Template[]>([]);
  const [events, setEvents] = useState<Event[]>([]);
  const [eventId, setEventId] = useState("");
  const [kind, setKind] = useState("STANDARD");
  const [error, setError] = useState(false);
  const [busy, setBusy] = useState(false);

  async function refresh() {
    const { data } = await axios.get<{ items: Draft[] }>("/editorial/drafts");
    setItems(data.items);
  }

  useEffect(() => {
    void Promise.all([
      refresh(),
      axios.get<{ templates: Template[] }>("/edit-art/templates").then(({ data }) => setTemplates(data.templates)),
      axios.get<{ items: Event[] }>("/editorial/sympla-events").then(({ data }) => setEvents(data.items)),
    ]).catch(() => setError(true));
  }, []);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = Object.fromEntries(new FormData(form));
    const source = events.find(({ id }) => id === eventId);
    const iso = (value: FormDataEntryValue | undefined) => value ? new Date(String(value)).toISOString() : "";
    setBusy(true);
    setError(false);
    void axios.post("/editorial/drafts", {
      kind,
      title: data.title || source?.title || "",
      summary: data.summary || source?.release.slice(0, 1500) || "",
      coupon: data.coupon || "",
      starts_at: iso(data.starts_at) || source?.starts_at || "",
      ends_at: iso(data.ends_at),
      scheduled_at: iso(data.scheduled_at),
      template_id: data.template_id ? Number(data.template_id) : null,
      sympla_id: eventId,
    }).then(async () => {
      form.reset();
      setKind("STANDARD");
      setEventId("");
      await refresh();
    }).catch(() => setError(true)).finally(() => setBusy(false));
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h1">{t("editorial.title")}</Typography>
      {error && <Alert severity="error">{t("integrations.error")}</Alert>}
      <Paper sx={{ p: 3 }}>
        <Stack component="form" onSubmit={submit} spacing={2}>
          <Typography variant="h2">Google Maps / Google Business Profile</Typography>
          <Typography>{t("editorial.localOnly")}</Typography>
          <TextField select value={kind} label={t("editorial.type")} onChange={(event) => setKind(event.target.value)}>
            {types.map((type) => <MenuItem key={type} value={type}>{t(`editorial.${type}`)}</MenuItem>)}
          </TextField>
          <TextField select value={eventId} label="Sympla" onChange={(event) => setEventId(event.target.value)}>
            <MenuItem value="">{t("editorial.none")}</MenuItem>
            {events.map(({ id, title }) => <MenuItem key={id} value={id}>{title}</MenuItem>)}
          </TextField>
          <TextField select name="template_id" label="Edit Art" defaultValue="">
            <MenuItem value="">{t("editorial.none")}</MenuItem>
            {templates.map(({ id, name }) => <MenuItem key={id} value={id}>{name}</MenuItem>)}
          </TextField>
          <TextField name="title" label={t("editorial.postTitle")} slotProps={{ htmlInput: { maxLength: 300 } }} />
          <TextField name="summary" label={t("editorial.summary")} multiline slotProps={{ htmlInput: { maxLength: 1500 } }} />
          {["EVENT", "OFFER"].includes(kind) && (
            <>
              <TextField name="starts_at" type="datetime-local" label={t("editorial.start")} slotProps={{ inputLabel: { shrink: true } }} />
              <TextField name="ends_at" type="datetime-local" label={t("editorial.end")} required slotProps={{ inputLabel: { shrink: true } }} />
            </>
          )}
          {kind === "OFFER" && <TextField name="coupon" label={t("editorial.coupon")} slotProps={{ htmlInput: { maxLength: 100 } }} />}
          <TextField name="scheduled_at" type="datetime-local" label={t("editorial.schedule")} slotProps={{ inputLabel: { shrink: true } }} />
          <Button type="submit" disabled={busy} variant="contained">{t("editorial.save")}</Button>
        </Stack>
      </Paper>
      {items.map((draft) => (
        <Paper key={draft.id} sx={{ p: 2 }}>
          <Stack spacing={1}>
            <Typography>{t(`editorial.${draft.payload.kind}`)} · {draft.payload.title || draft.payload.summary}</Typography>
            <Typography>{draft.scheduled_at ? new Date(draft.scheduled_at).toLocaleString(i18n.language) : t("editorial.none")}</Typography>
            <Button color="error" onClick={() => void axios.delete(`/editorial/drafts/${draft.id}`).then(refresh).catch(() => setError(true))}>
              {t("editorial.remove")}
            </Button>
          </Stack>
        </Paper>
      ))}
    </Stack>
  );
}

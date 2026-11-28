import axios from "axios";
import { FormEvent, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Navigate } from "react-router-dom";

import { Alert, Box, Button, MenuItem, Paper, Stack, TextField, Typography } from "@mui/material";

import { useAuth } from "@/contexts/AuthContext";

interface Template {
  id: number;
  name: string;
  width: number;
  height: number;
  settings: Partial<{ x: number; y: number; margin: number; size: number; align: string }>;
}

const formats = {
  feed: [1080, 1080],
  stories: [1080, 1920],
  website: [1200, 630],
  custom: [1080, 1080],
};

export default function EditArt() {
  const { t } = useTranslation();
  const { isAuthenticated, loading } = useAuth();
  const [templates, setTemplates] = useState<Template[]>([]);
  const [selected, setSelected] = useState("");
  const [format, setFormat] = useState<keyof typeof formats>("feed");
  const [preview, setPreview] = useState("");
  const [error, setError] = useState(false);
  const [layoutSaved, setLayoutSaved] = useState(false);
  const [busy, setBusy] = useState(false);
  const template = templates.find(({ id }) => String(id) === selected);

  async function refreshTemplates() {
    const { data } = await axios.get<{ templates: Template[] }>("/edit-art/templates");
    setTemplates(data.templates);
  }

  useEffect(() => {
    if (isAuthenticated) void refreshTemplates().catch(() => setError(true));
  }, [isAuthenticated]);

  useEffect(() => () => {
    if (preview) URL.revokeObjectURL(preview);
  }, [preview]);

  if (loading) return null;
  if (!isAuthenticated) return <Navigate to="/auth/sign-in" replace />;

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError(false);
    setLayoutSaved(false);
    try {
      await action();
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  }

  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    void run(async () => {
      const response = await axios.post<{ id: number }>("/edit-art/templates", data);
      await refreshTemplates();
      setSelected(String(response.data.id));
      setPreview("");
    });
  }

  function layoutFields(form: HTMLFormElement) {
    const data = new FormData(form);
    return {
      align: data.get("align"),
      x: Number(data.get("x")),
      y: Number(data.get("y")),
      margin: Number(data.get("margin")),
      size: Number(data.get("size")),
    };
  }

  function render(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const settings = { ...layoutFields(event.currentTarget), text: data.get("text") };
    void run(async () => {
      const { data: image } = await axios.post<Blob>(
        `/edit-art/templates/${selected}/render`,
        settings,
        { responseType: "blob" },
      );
      setPreview(URL.createObjectURL(image));
    });
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h1">{t("edit-art.title")}</Typography>
      {error && <Alert severity="error">{t("edit-art.error")}</Alert>}
      <Paper sx={{ p: 3 }}>
        <Stack component="form" onSubmit={save} spacing={2}>
          <TextField name="name" label={t("edit-art.name")} required inputProps={{ maxLength: 100 }} />
          <TextField select label={t("edit-art.format")} value={format}
            onChange={(event) => setFormat(event.target.value as keyof typeof formats)}>
            {Object.keys(formats).map((key) => <MenuItem key={key} value={key}>{t(`edit-art.${key}`)}</MenuItem>)}
          </TextField>
          <Stack key={format} direction="row" spacing={2}>
            {(["width", "height"] as const).map((name, index) => (
              <TextField key={name} name={name} label={t(`edit-art.${name}`)} type="number" required
                defaultValue={formats[format][index]} inputProps={{ min: 1, max: 4096 }} />
            ))}
          </Stack>
          <label>{t("edit-art.background")} <input name="background" type="file" accept="image/png,image/jpeg" /></label>
          <label>{t("edit-art.font")} <input name="font" type="file" accept=".ttf,.otf" /></label>
          <Button type="submit" variant="contained" disabled={busy}>{t("edit-art.save")}</Button>
        </Stack>
      </Paper>
      {templates.length > 0 && (
        <Paper sx={{ p: 3 }}>
          <Stack spacing={2}>
            <TextField select label={t("edit-art.template")} value={selected}
              onChange={(event) => { setSelected(event.target.value); setPreview(""); setLayoutSaved(false); }}>
              {templates.map(({ id, name }) => <MenuItem key={id} value={String(id)}>{name}</MenuItem>)}
            </TextField>
            {template && (
              <Stack key={template.id} component="form" onSubmit={render} spacing={2}>
                <TextField name="text" label={t("edit-art.text")} multiline required inputProps={{ maxLength: 1000 }} />
                <TextField select name="align" label={t("edit-art.align")} defaultValue={template.settings.align ?? "center"}>
                  {["left", "center", "right"].map((key) => <MenuItem key={key} value={key}>{t(`edit-art.${key}`)}</MenuItem>)}
                </TextField>
                <Stack direction={{ xs: "column", sm: "row" }} spacing={2}>
                  {Object.entries({ x: Math.floor(template.width / 2), y: 24, margin: 24, size: 48, ...template.settings }).filter(([key]) => key !== "align").map(([key, value]) => (
                    <TextField key={key} name={key} label={t(`edit-art.${key}`)} type="number" required defaultValue={value} />
                  ))}
                </Stack>
                <Button type="submit" variant="contained" disabled={busy}>{t("edit-art.preview")}</Button>
                <Button disabled={busy} onClick={(event) => {
                  const form = event.currentTarget.closest("form");
                  if (!form) return;
                  const settings = layoutFields(form);
                  void run(async () => {
                    await axios.put(`/edit-art/templates/${selected}/layout`, settings);
                    await refreshTemplates();
                    setLayoutSaved(true);
                  });
                }}>{t("edit-art.save-layout")}</Button>
                {layoutSaved && <Alert severity="success">{t("edit-art.layout-saved")}</Alert>}
                {preview && (
                  <>
                    <Box component="img" src={preview} alt={t("edit-art.preview")} sx={{ maxWidth: "100%", alignSelf: "center" }} />
                    <Button href={preview} download="edit-art.png">{t("edit-art.download")}</Button>
                  </>
                )}
                <Button color="error" disabled={busy} onClick={() => void run(async () => {
                  await axios.delete(`/edit-art/templates/${selected}`);
                  await refreshTemplates();
                  setSelected("");
                  setPreview("");
                })}>{t("edit-art.remove")}</Button>
              </Stack>
            )}
          </Stack>
        </Paper>
      )}
    </Stack>
  );
}

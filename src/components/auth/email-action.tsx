import axios from "axios";
import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import { Alert, Button, Paper, Stack, TextField, Typography } from "@mui/material";

const actions = {
  "verify/request": ["Solicitar confirmação de e-mail", "Se a conta estiver pendente, enviaremos um link."],
  "verify/confirm": ["Confirmar e-mail", "E-mail confirmado. Você já pode entrar."],
  "reset/request": ["Recuperar senha", "Se houver uma conta, enviaremos um link de recuperação."],
  "reset/confirm": ["Definir nova senha", "Senha atualizada. Entre novamente."],
} as const;

export default function EmailAction({ action }: { action: keyof typeof actions }) {
  const [feedback, setFeedback] = useState<"success" | "error" | "">("");
  const [busy, setBusy] = useState(false);
  const [token] = useState(() => new URLSearchParams(window.location.hash.slice(1)).get("token") ?? "");
  const isRequest = action.endsWith("/request");
  const [title, confirmation] = actions[action];

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    try {
      await axios.post(`/email/${action}`, { ...values, token });
      if (!isRequest) history.replaceState(null, "", location.pathname);
      setFeedback("success");
    } catch {
      setFeedback("error");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Paper sx={{ p: 4, maxWidth: 520, mx: "auto", mt: 8 }}>
      <Stack component="form" spacing={2} onSubmit={submit}>
        <Typography variant="h1">{title}</Typography>
        {feedback === "success" && <Alert severity="success">{confirmation}</Alert>}
        {feedback === "error" && <Alert severity="error">Não foi possível concluir a operação. Confira o link ou tente mais tarde.</Alert>}
        {isRequest && <TextField name="email" label="E-mail" type="email" required autoComplete="email" />}
        {action === "reset/confirm" && <TextField name="password" label="Nova senha" type="password" required autoComplete="new-password"
          slotProps={{ htmlInput: { minLength: 12, maxLength: 256 } }} />}
        <Button type="submit" variant="contained" disabled={busy || feedback === "success" || (!isRequest && !token)}>Continuar</Button>
        <Link to="/auth/sign-in">Voltar para entrar</Link>
      </Stack>
    </Paper>
  );
}

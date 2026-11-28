import axios from "axios";
import { useEffect, useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { Box, Button, Paper, Stack, Typography } from "@mui/material";
import { useAuth } from "@/contexts/AuthContext";

export default function LegalPage({ document }: { document: "privacy" | "terms" | "deletion" }) {
  const { loading } = useAuth();
  const [text, setText] = useState<string>();
  const [unavailable, setUnavailable] = useState(false);
  useEffect(() => {
    if (loading) return;
    const cancellation = new AbortController();
    axios.get<{ text: string }>(`/integrations/legal/${document}`, { signal: cancellation.signal })
      .then(({ data }) => setText(data.text))
      .catch(() => { if (!cancellation.signal.aborted) setUnavailable(true); });
    return () => cancellation.abort();
  }, [document, loading]);

  if (unavailable) return <Navigate to="/404" replace />;
  if (!text) return null;
  const [title, ...paragraphs] = text.trim().split(/\n\n+/);

  return (
    <Box sx={{ maxWidth: 860, mx: "auto", px: 2, py: 5 }}>
      <Paper sx={{ p: 4 }}>
        <Stack spacing={2}>
          <Typography variant="h1">{title.replace(/^#\s*/, "")}</Typography>
          {paragraphs.map((paragraph) => (
            <Typography key={paragraph} sx={{ whiteSpace: "pre-wrap" }}>{paragraph.replace(/\*\*/g, "")}</Typography>
          ))}
          <Button component={Link} to="/auth/sign-in">EditX</Button>
        </Stack>
      </Paper>
    </Box>
  );
}

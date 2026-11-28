import axios from "axios";
import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Alert, Button, Stack, Typography } from "@mui/material";

interface Business { id: string; name: string }
interface Location { name: string; title: string; storefrontAddress?: { addressLines?: string[]; locality?: string } }
interface LocalPost { name: string; summary?: string; state?: string; topicType?: string }
interface Page<T> { items: T[]; next_page?: string }

export default function GoogleLocations({ accountId }: { accountId: number }) {
  const { t } = useTranslation();
  const root = `/integrations/google-business/${accountId}/businesses`;
  const [businesses, setBusinesses] = useState<Page<Business>>();
  const [locations, setLocations] = useState<Page<Location>>();
  const [posts, setPosts] = useState<Page<LocalPost>>();
  const [business, setBusiness] = useState("");
  const [location, setLocation] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function load<T>(path: string, apply: (data: Page<T>) => void, page?: string) {
    setBusy(true);
    setError("");
    try {
      const { data } = await axios.get<Page<T>>(path, { params: { page } });
      apply(data);
    } catch (failure) {
      const code = axios.isAxiosError(failure) ? failure.response?.data?.error : "";
      setError(["reconnect_required", "provider_permission_required", "provider_quota"].includes(code) ? code : "error");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Stack spacing={1}>
      {error && <Alert severity="error">{t(`integrations.${error}`)}</Alert>}
      <Button onClick={() => void load(root, setBusinesses)} disabled={busy}>{t("integrations.businesses")}</Button>
      {businesses?.items.map((item) => (
        <Button key={item.id} disabled={busy} onClick={() => {
          setBusiness(item.id);
          setLocations(undefined);
          setPosts(undefined);
          void load(`${root}/${item.id}/locations`, setLocations);
        }}>{item.name || item.id}</Button>
      ))}
      {businesses?.next_page && <Button disabled={busy} onClick={() => void load<Business>(root,
        data => setBusinesses({ ...data, items: [...businesses.items, ...data.items] }),
        businesses.next_page)}>{t("integrations.more")}</Button>}
      {locations?.items.map((item) => (
        <Stack key={item.name}>
          <Button disabled={busy} onClick={() => {
            const identifier = item.name.replace(/^locations\//, "");
            if (!/^\d+$/.test(identifier)) return;
            setLocation(identifier);
            setPosts(undefined);
            void load(`${root}/${business}/locations/${identifier}/posts`, setPosts);
          }}>{item.title}</Button>
          {item.storefrontAddress && <Typography variant="body2">
            {[...(item.storefrontAddress.addressLines ?? []), item.storefrontAddress.locality].filter(Boolean).join(", ")}
          </Typography>}
        </Stack>
      ))}
      {locations?.next_page && <Button disabled={busy} onClick={() => void load<Location>(`${root}/${business}/locations`,
        data => setLocations({ ...data, items: [...locations.items, ...data.items] }),
        locations.next_page)}>{t("integrations.more")}</Button>}
      {posts && <Typography variant="h3">{t("integrations.postHistory")}</Typography>}
      {posts?.items.map((post) => <Typography key={post.name}>{[post.topicType, post.state, post.summary].filter(Boolean).join(" · ")}</Typography>)}
      {posts?.next_page && <Button disabled={busy} onClick={() => void load<LocalPost>(`${root}/${business}/locations/${location}/posts`,
        data => setPosts({ ...data, items: [...posts.items, ...data.items] }),
        posts.next_page)}>{t("integrations.more")}</Button>}
    </Stack>
  );
}

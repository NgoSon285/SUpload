import { useEffect, useState } from "react";
import { Alert, Badge, Button, Code, CopyButton, Group, List, Stack, Text, TextInput } from "@mantine/core";
import { IconBolt, IconCheck, IconCopy } from "@tabler/icons-react";

import { webhookApi } from "../../api/endpoints";
import { notifyErr, notifyOk } from "../../components";
import { when } from "../../lib/time";

function Copyable({ label, value, testId }) {
  return (
    <TextInput label={label} value={value} readOnly data-testid={testId}
      rightSection={<CopyButton value={value}>{({ copied, copy }) => (
        <Button size="compact-xs" variant="subtle" onClick={copy} aria-label={`Chép ${label}`}>{copied ? <IconCheck size={14} /> : <IconCopy size={14} />}</Button>
      )}</CopyButton>} rightSectionWidth={44} />
  );
}

/** Webhook: Facebook báo bình luận mới ngay lập tức (chỉ khi chạy trên máy chủ có tên miền). */
export function WebhookCard() {
  const [w, setW] = useState(null);
  const [busy, setBusy] = useState(false);
  const load = () => webhookApi.info().then(setW, (e) => notifyErr(e.message));
  useEffect(() => { load(); }, []);
  if (!w) return null;
  if (!w.available) return <Text size="sm" c="dimmed">Cần đặt <Code>SUPLOAD_PUBLIC_URL</Code> (địa chỉ https của trang) để dùng webhook.</Text>;
  const subscribe = async () => {
    setBusy(true);
    try { const r = await webhookApi.subscribe(); notifyOk(`Đã bật cho ${r.subscribed} Page`); if (r.failed.length) notifyErr(r.failed.map((f) => `${f.page}: ${f.error}`).join("\n")); load(); }
    catch (e) { notifyErr(e.message); }
    setBusy(false);
  };
  return (
    <Stack gap="sm" data-testid="webhook-card">
      <Text size="sm" c="dimmed">
        Bật để Facebook báo <b>ngay</b> khi có bình luận mới (trả lời tự động, ẩn SĐT gần như tức thì), thay vì SUpload hỏi 3 phút/lần.
      </Text>
      <List size="sm" type="ordered" spacing={4}>
        <List.Item>Vào App của bạn trên developers.facebook.com → <b>Webhooks</b> (thêm sản phẩm nếu chưa có) → chọn <b>Page</b> → <b>Subscribe to this object</b>.</List.Item>
        <List.Item>Dán 2 giá trị dưới đây vào <b>Callback URL</b> và <b>Verify token</b> → <b>Verify and save</b> → bật trường <b>feed</b>.</List.Item>
        <List.Item>Bấm <b>Bật cho các Page</b> bên dưới (token cần quyền <Code>pages_manage_metadata</Code>).</List.Item>
      </List>
      <Copyable label="Callback URL" value={w.callback_url} testId="webhook-url" />
      <Copyable label="Verify token" value={w.verify_token} testId="webhook-token" />
      {!w.app_secret_set && <Alert color="orange" variant="light" py="xs">Chưa lưu <b>App Secret</b>: SUpload cần nó để kiểm tra chữ ký của Facebook. Nhập ở mục Thêm Page.</Alert>}
      <Group gap={6}>
        {w.pages.map((p) => <Badge key={p.id} variant="light" color={p.subscribed ? "teal" : "gray"} style={{ textTransform: "none" }}>{p.name}: {p.subscribed ? "đã bật" : "chưa bật"}</Badge>)}
      </Group>
      <Group justify="space-between">
        <Text size="xs" c="dimmed">{w.last_event_at ? `Sự kiện gần nhất ${when(w.last_event_at)} · tổng ${w.events} bình luận` : "Chưa nhận sự kiện nào"}</Text>
        <Button leftSection={<IconBolt size={16} />} onClick={subscribe} loading={busy} disabled={!w.pages.length}>Bật cho các Page</Button>
      </Group>
    </Stack>
  );
}

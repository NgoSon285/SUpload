import { useEffect, useState } from "react";
import { ActionIcon, Alert, Avatar, Badge, Button, Group, Menu, Modal, Paper, PasswordInput, Select, Stack, Text, TextInput } from "@mantine/core";
import { modals } from "@mantine/modals";
import { IconBrowser, IconDots, IconKey, IconPencil, IconPlugConnected, IconStar, IconTrash, IconWorld } from "@tabler/icons-react";

import { pagesApi, settingsApi } from "../../api/endpoints";
import { notifyErr, notifyOk } from "../../components";
import { KIND_LABEL, pageInitial } from "../../lib/page";
import { when } from "../../lib/time";
import { loginStatus } from "./AddPageCard";

function HealthLine({ page }) {
  const h = page.health;
  if (!h) {
    return <Text size="xs" c="dimmed">{page.kind === "api" ? "Chưa kiểm tra kết nối" : "Page qua trình duyệt: bấm Kiểm tra để thử đăng nhập"}</Text>;
  }
  return h.ok
    ? <Text size="xs" c="teal" data-testid="health-ok">● Kết nối tốt · kiểm tra lúc {when(h.checked_at)}</Text>
    : <Text size="xs" c="red" data-testid="health-bad">● {h.error}</Text>;
}

/** Chọn profile Donut Browser cho một Page qua trình duyệt (hoặc bỏ, dùng phiên Facebook chung). */
function DonutModal({ page, donut, onClose, onChanged }) {
  const [value, setValue] = useState("");
  const [saving, setSaving] = useState(false);
  useEffect(() => { setValue(page?.donut_profile_id || ""); }, [page]);
  if (!page) return null;
  const options = [
    { value: "", label: "Không dùng Donut (phiên Facebook chung)" },
    ...(donut?.profiles || []).map((p) => ({ value: p.id, label: p.name + (p.running ? " (đang mở)" : "") })),
    ...(value && !(donut?.profiles || []).some((p) => p.id === value) ? [{ value, label: value }] : []),
  ];
  const save = async () => {
    setSaving(true);
    try { await pagesApi.edit(page.id, { donut_profile_id: value }); notifyOk(value ? "Page sẽ đăng qua profile Donut" : "Page dùng lại phiên Facebook chung"); onChanged(); onClose(); }
    catch (e) { notifyErr(e.message); }
    setSaving(false);
  };
  const login = async () => {  // mở profile Donut để đăng nhập Facebook trong đó
    try { await settingsApi.browser("login", page.id); notifyOk("Đang mở profile Donut: đăng nhập Facebook trong cửa sổ đó"); onChanged(); }
    catch (e) { notifyErr(e.message); }
  };
  return (
    <Modal opened onClose={onClose} title={<Text fw={600}>Profile Donut · {page.name}</Text>} centered radius="lg">
      <Stack>
        {!donut ? <Text size="sm" c="dimmed">Đang kết nối Donut…</Text>
          : !donut.has_token ? <Alert color="orange" variant="light" py="xs"><Text size="sm">Chưa có token Donut: Cài đặt → Cách đăng → Donut Browser.</Text></Alert>
          : donut.error && <Alert color="red" variant="light" py="xs"><Text size="sm">{donut.error}</Text></Alert>}
        <Select label="Profile" data={options} value={value} onChange={(v) => setValue(v ?? "")} allowDeselect={false} data-testid="donut-profile" />
        <Text size="xs" c="dimmed">
          Mỗi Page nên một profile riêng (proxy + fingerprint riêng). Đăng nhập Facebook trong profile đó một lần, rồi bấm Kiểm tra ở Page.
        </Text>
        <Group justify="space-between">
          <Button variant="subtle" leftSection={<IconWorld size={16} />} disabled={!page.donut_profile_id || page.donut_profile_id !== value} onClick={login}>
            Mở để đăng nhập
          </Button>
          <Group gap="xs">
            <Button variant="default" onClick={onClose}>Huỷ</Button>
            <Button onClick={save} loading={saving} disabled={value === (page.donut_profile_id || "")}>Lưu</Button>
          </Group>
        </Group>
      </Stack>
    </Modal>
  );
}

/** Danh sách Page đã kết nối và thao tác trên từng Page. */
export function PagesCard({ pages, perPageToday, dailyMax, login, longLived, onChanged }) {
  const [results, setResults] = useState({}); // {pageId: {color, text}}
  const [renaming, setRenaming] = useState(null);
  const [name, setName] = useState("");
  const [tokenFor, setTokenFor] = useState(null); // Page đang đổi Access Token
  const [token, setToken] = useState("");
  const [savingToken, setSavingToken] = useState(false);
  const [donutFor, setDonutFor] = useState(null); // Page đang chọn profile Donut
  const [donut, setDonut] = useState(null); // trạng thái Donut + danh sách profile
  const usesDonut = pages.some((p) => p.donut_profile_id);
  useEffect(() => { if (usesDonut || donutFor) settingsApi.donut().then(setDonut).catch(() => {}); }, [usesDonut, donutFor]);
  const donutName = (id) => donut?.profiles?.find((x) => x.id === id)?.name || id;

  const test = async (p) => {
    setResults((r) => ({ ...r, [p.id]: { color: "orange", text: "Đang kiểm tra…" } }));
    try {
      const j = await pagesApi.test(p.id);
      // Page trình duyệt: kiểm tra chạy nền, kết quả lấy từ state.login (tự cập nhật) thay vì câu "Đang kiểm tra…"
      setResults((r) => ({ ...r, [p.id]: j.pending ? { live: true } : { color: "teal", text: j.text } }));
      onChanged();
    } catch (e) { setResults((r) => ({ ...r, [p.id]: { color: "red", text: e.message } })); }
  };
  const setDefault = async (p) => { await pagesApi.setDefault(p.id); notifyOk(`“${p.name}” là Page mặc định`); onChanged(); };
  const remove = (p) => modals.openConfirmModal({
    title: `Xoá Page “${p.name}”?`,
    children: <Text size="sm">Ứng dụng sẽ không đăng lên Page này nữa. Bài đã đăng trên Facebook không bị ảnh hưởng.</Text>,
    labels: { confirm: "Xoá Page", cancel: "Huỷ" }, confirmProps: { color: "red" },
    onConfirm: async () => {
      try { await pagesApi.remove(p.id); notifyOk("Đã xoá Page"); onChanged(); }
      catch (e) { notifyErr(e.message, "Chưa xoá được Page"); }
    },
  });
  const saveToken = async () => {  // máy chủ đổi User token -> Page token nếu cần, lưu rồi kiểm tra kết nối
    setSavingToken(true);
    try {
      const j = await pagesApi.changeToken(tokenFor.id, token.trim());
      setResults((r) => ({ ...r, [tokenFor.id]: { color: "teal", text: j.text } }));
      notifyOk("Đã đổi Access Token");
      setTokenFor(null); setToken(""); onChanged();
    } catch (e) { notifyErr(e.message, "Chưa đổi được token"); }
    setSavingToken(false);
  };
  const saveName = async () => {
    try { await pagesApi.edit(renaming.id, { name }); setRenaming(null); onChanged(); }
    catch (e) { notifyErr(e.message); }
  };

  if (!pages.length) {
    return <Alert color="indigo" variant="light" icon={<IconPlugConnected />}>Chưa kết nối Page nào. Thêm Page ở mục bên dưới để bắt đầu đăng bài.</Alert>;
  }
  return (
    <Stack gap="xs">
      {pages.map((p) => (
        <Paper key={p.id} withBorder p="sm" radius="md" data-testid="page-row">
          <Group justify="space-between" wrap="nowrap">
            <Group gap="sm" wrap="nowrap" style={{ minWidth: 0 }}>
              <Avatar radius="xl" variant="gradient" gradient={{ from: "indigo", to: "violet" }}>{pageInitial(p)}</Avatar>
              <div style={{ minWidth: 0 }}>
                <Group gap={6} wrap="nowrap">
                  <Text fw={600} size="sm" truncate>{p.name}</Text>
                  {p.default && <Badge size="xs" color="teal" variant="light">Mặc định</Badge>}
                  {p.instagram && <Badge size="xs" color="pink" variant="light" style={{ textTransform: "none" }}>Instagram @{p.instagram.username}</Badge>}
                </Group>
                <Text size="xs" c="dimmed" truncate>
                  {KIND_LABEL[p.kind]}{p.donut_profile_id && ` (Donut: ${donutName(p.donut_profile_id)})`} · {p.kind === "api" ? `ID ${p.fb_page_id}` : p.url}
                  {" · "}hôm nay {perPageToday?.[p.id] ?? 0}{dailyMax ? `/${dailyMax}` : ""} bài
                </Text>
                <HealthLine page={p} />
              </div>
            </Group>
            <Group gap={4} wrap="nowrap">
              <Button size="xs" variant="default" leftSection={<IconPlugConnected size={14} />} onClick={() => test(p)}>Kiểm tra</Button>
              <Menu position="bottom-end" withinPortal>
                <Menu.Target><ActionIcon variant="subtle" color="gray" aria-label={`Thao tác với Page ${p.name}`}><IconDots size={18} /></ActionIcon></Menu.Target>
                <Menu.Dropdown>
                  {!p.default && <Menu.Item leftSection={<IconStar size={16} />} onClick={() => setDefault(p)}>Đặt làm mặc định</Menu.Item>}
                  <Menu.Item leftSection={<IconPencil size={16} />} onClick={() => { setRenaming(p); setName(p.name); }}>Đổi tên hiển thị</Menu.Item>
                  {p.kind === "api" && <Menu.Item leftSection={<IconKey size={16} />} onClick={() => { setTokenFor(p); setToken(""); }}>Đổi Access Token</Menu.Item>}
                  {p.kind === "browser" && <Menu.Item leftSection={<IconBrowser size={16} />} onClick={() => setDonutFor(p)}>Profile Donut Browser…</Menu.Item>}
                  <Menu.Divider />
                  <Menu.Item color="red" leftSection={<IconTrash size={16} />} onClick={() => remove(p)}>Xoá Page</Menu.Item>
                </Menu.Dropdown>
              </Menu>
            </Group>
          </Group>
          {(() => {
            const r = results[p.id]?.live ? (([color, text]) => ({ color, text }))(loginStatus(login) || ["orange", "Đang kiểm tra…"]) : results[p.id];
            return r && <Alert mt="xs" py={6} variant="light" color={r.color} data-testid="page-test-result"><Text size="sm">{r.text}</Text></Alert>;
          })()}
        </Paper>
      ))}
      <Text size="xs" c="dimmed">Bài và flow không chọn Page riêng sẽ đăng lên Page mặc định.</Text>

      <Modal opened={!!tokenFor} onClose={() => setTokenFor(null)} title={<Text fw={600}>Đổi Access Token · {tokenFor?.name}</Text>} centered radius="lg">
        <Stack>
          <PasswordInput
            label="Access Token mới" placeholder="EAA…" value={token} onChange={(e) => setToken(e.currentTarget.value)} data-autofocus data-testid="new-token"
            description="Dán User Access Token (ứng dụng tự lấy Page token của Page này) hoặc Page Access Token."
          />
          {!longLived && (
            <Alert variant="light" color="orange" py="xs">
              <Text size="xs">Chưa có App ID / App Secret (mục Thêm Page → Qua Graph API): User token sẽ không đổi được sang token dài hạn, Page token có thể hết hạn sau vài giờ.</Text>
            </Alert>
          )}
          <Group justify="flex-end">
            <Button variant="default" onClick={() => setTokenFor(null)}>Huỷ</Button>
            <Button onClick={saveToken} loading={savingToken} disabled={!token.trim()}>Lưu & kiểm tra</Button>
          </Group>
        </Stack>
      </Modal>

      <DonutModal page={donutFor} donut={donut} onClose={() => setDonutFor(null)} onChanged={onChanged} />

      <Modal opened={!!renaming} onClose={() => setRenaming(null)} title={<Text fw={600}>Đổi tên hiển thị</Text>} centered radius="lg">
        <Stack>
          <TextInput label="Tên" value={name} onChange={(e) => setName(e.currentTarget.value)} data-autofocus maxLength={80} />
          <Group justify="flex-end"><Button variant="default" onClick={() => setRenaming(null)}>Huỷ</Button><Button onClick={saveName} disabled={!name.trim()}>Lưu</Button></Group>
        </Stack>
      </Modal>
    </Stack>
  );
}


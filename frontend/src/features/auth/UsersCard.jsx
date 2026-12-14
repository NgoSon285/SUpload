import { useEffect, useState } from "react";
import { ActionIcon, Badge, Button, Group, Menu, Paper, PasswordInput, SegmentedControl, Stack, Text, TextInput } from "@mantine/core";
import { modals } from "@mantine/modals";
import { IconDots, IconKey, IconTrash, IconUserPlus } from "@tabler/icons-react";

import { authApi } from "../../api/endpoints";
import { notifyErr, notifyOk } from "../../components";
import { when } from "../../lib/time";

/** Quản lý tài khoản đăng nhập (quản trị viên, khi chạy trên máy chủ). */
export function UsersCard({ me }) {
  const [users, setUsers] = useState([]);
  const [f, setF] = useState({ username: "", password: "", role: "member" });
  const load = () => authApi.users().then((r) => setUsers(r.users), (e) => notifyErr(e.message));
  useEffect(() => { load(); }, []);

  const add = async () => {
    try { await authApi.addUser(f.username, f.password, f.role); notifyOk(`Đã thêm tài khoản ${f.username}`); setF({ username: "", password: "", role: "member" }); load(); }
    catch (e) { notifyErr(e.message); }
  };
  const remove = (u) => modals.openConfirmModal({
    title: `Xoá tài khoản ${u.username}?`, children: <Text size="sm">Người này sẽ bị đăng xuất ngay và không đăng nhập lại được.</Text>,
    labels: { confirm: "Xoá", cancel: "Huỷ" }, confirmProps: { color: "red" },
    onConfirm: async () => { try { await authApi.removeUser(u.username); load(); } catch (e) { notifyErr(e.message); } },
  });
  const reset = (u) => {
    let value = "";
    modals.openConfirmModal({
      title: `Đặt lại mật khẩu cho ${u.username}`,
      children: <PasswordInput label="Mật khẩu mới" description="Ít nhất 8 ký tự. Gửi riêng cho người dùng." onChange={(e) => { value = e.currentTarget.value; }} autoComplete="new-password" />,
      labels: { confirm: "Lưu", cancel: "Huỷ" },
      onConfirm: async () => { try { await authApi.resetPassword(u.username, value); notifyOk("Đã đặt lại mật khẩu"); } catch (e) { notifyErr(e.message); } },
    });
  };

  return (
    <Stack gap="sm" data-testid="users-card">
      <Text size="sm" c="dimmed">
        <b>Quản trị viên</b> làm được mọi việc. <b>Nhân viên</b> soạn bài, lên lịch, trả lời bình luận nhưng không đổi được cài đặt, Page hay tài khoản.
      </Text>
      {users.map((u) => (
        <Paper key={u.username} withBorder p="sm" radius="md">
          <Group justify="space-between" wrap="nowrap">
            <div>
              <Group gap={6}><Text fw={600} size="sm">{u.username}</Text>
                <Badge size="xs" variant="light" color={u.role === "admin" ? "indigo" : "gray"}>{u.role === "admin" ? "Quản trị" : "Nhân viên"}</Badge>
                {u.username === me?.username && <Badge size="xs" variant="outline">Bạn</Badge>}</Group>
              {u.created_at && <Text size="xs" c="dimmed">Tạo lúc {when(u.created_at)}</Text>}
            </div>
            {u.username !== me?.username && (
              <Menu withinPortal position="bottom-end">
                <Menu.Target><ActionIcon variant="subtle" color="gray" aria-label={`Thao tác với ${u.username}`}><IconDots size={16} /></ActionIcon></Menu.Target>
                <Menu.Dropdown>
                  <Menu.Item leftSection={<IconKey size={16} />} onClick={() => reset(u)}>Đặt lại mật khẩu</Menu.Item>
                  <Menu.Item color="red" leftSection={<IconTrash size={16} />} onClick={() => remove(u)}>Xoá tài khoản</Menu.Item>
                </Menu.Dropdown>
              </Menu>
            )}
          </Group>
        </Paper>
      ))}
      <Paper withBorder p="sm" radius="md">
        <Text size="sm" fw={500} mb={6}>Thêm tài khoản</Text>
        <Group align="flex-end" gap="xs" wrap="wrap">
          <TextInput label="Tên đăng nhập" placeholder="nhanvien1" value={f.username} onChange={(e) => setF({ ...f, username: e.currentTarget.value })} w={170} />
          <PasswordInput label="Mật khẩu" value={f.password} onChange={(e) => setF({ ...f, password: e.currentTarget.value })} w={170} autoComplete="new-password" />
          <SegmentedControl value={f.role} onChange={(v) => setF({ ...f, role: v })} data={[{ value: "member", label: "Nhân viên" }, { value: "admin", label: "Quản trị" }]} />
          <Button leftSection={<IconUserPlus size={16} />} onClick={add} disabled={!f.username || !f.password}>Thêm</Button>
        </Group>
      </Paper>
    </Stack>
  );
}

import { useState } from "react";
import { Avatar, Button, Group, Menu, Modal, PasswordInput, Stack, Text, UnstyledButton } from "@mantine/core";
import { IconChevronDown, IconKey, IconLogout, IconUsers } from "@tabler/icons-react";

import { authApi } from "../../api/endpoints";
import { notifyErr, notifyOk } from "../../components";

const ROLE = { admin: "Quản trị viên", member: "Nhân viên" };

/** Menu tài khoản ở thanh trên cùng (chỉ khi chạy trên máy chủ). */
export function AccountMenu({ user, onLogout, onUsers }) {
  const [pw, setPw] = useState(null); // {current, next, again}
  const save = async () => {
    if (pw.next !== pw.again) return notifyErr("Hai mật khẩu mới chưa khớp");
    try { await authApi.changePassword(pw.current, pw.next); notifyOk("Đã đổi mật khẩu. Các thiết bị khác sẽ phải đăng nhập lại."); setPw(null); }
    catch (e) { notifyErr(e.message); }
  };
  const logout = async () => { try { await authApi.logout(); } catch { /* đã hết phiên */ } onLogout(); };
  return (
    <>
      <Menu position="bottom-end" withinPortal width={220}>
        <Menu.Target>
          <UnstyledButton data-testid="account-menu" aria-label="Tài khoản">
            <Group gap={6} wrap="nowrap">
              <Avatar size="sm" radius="xl" color="indigo">{user.username.slice(0, 1).toUpperCase()}</Avatar>
              <Text size="sm" fw={500} visibleFrom="xs">{user.username}</Text>
              <IconChevronDown size={14} />
            </Group>
          </UnstyledButton>
        </Menu.Target>
        <Menu.Dropdown>
          <Menu.Label>{ROLE[user.role] || user.role}</Menu.Label>
          <Menu.Item leftSection={<IconKey size={16} />} onClick={() => setPw({ current: "", next: "", again: "" })}>Đổi mật khẩu</Menu.Item>
          {user.role === "admin" && <Menu.Item leftSection={<IconUsers size={16} />} onClick={onUsers}>Quản lý người dùng</Menu.Item>}
          <Menu.Divider />
          <Menu.Item color="red" leftSection={<IconLogout size={16} />} onClick={logout}>Đăng xuất</Menu.Item>
        </Menu.Dropdown>
      </Menu>
      <Modal opened={!!pw} onClose={() => setPw(null)} title="Đổi mật khẩu" radius="lg">
        {pw && (
          <Stack gap="sm">
            <PasswordInput label="Mật khẩu hiện tại" value={pw.current} onChange={(e) => setPw({ ...pw, current: e.currentTarget.value })} autoComplete="current-password" />
            <PasswordInput label="Mật khẩu mới" description="Ít nhất 8 ký tự" value={pw.next} onChange={(e) => setPw({ ...pw, next: e.currentTarget.value })} autoComplete="new-password" />
            <PasswordInput label="Nhập lại mật khẩu mới" value={pw.again} onChange={(e) => setPw({ ...pw, again: e.currentTarget.value })} autoComplete="new-password" />
            <Group justify="flex-end"><Button variant="default" onClick={() => setPw(null)}>Huỷ</Button><Button onClick={save}>Lưu</Button></Group>
          </Stack>
        )}
      </Modal>
    </>
  );
}

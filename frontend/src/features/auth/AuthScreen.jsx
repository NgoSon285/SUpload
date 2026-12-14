import { useState } from "react";
import { Alert, Anchor, Button, Card, Center, Checkbox, Code, PasswordInput, Stack, Text, TextInput, Title } from "@mantine/core";
import { IconLock, IconSend, IconShieldCheck } from "@tabler/icons-react";

import { authApi } from "../../api/endpoints";

/** Màn hình đăng nhập (và tạo tài khoản quản trị lần đầu) khi SUpload chạy trên máy chủ. */
export function AuthScreen({ needsSetup, onDone }) {
  const [username, setUsername] = useState(needsSetup ? "admin" : "");
  const [password, setPassword] = useState("");
  const [password2, setPassword2] = useState("");
  const [code, setCode] = useState("");
  const [remember, setRemember] = useState(true);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setErr("");
    if (needsSetup && password !== password2) return setErr("Hai mật khẩu chưa khớp");
    setBusy(true);
    try {
      if (needsSetup) await authApi.setup(code, username, password);
      else await authApi.login(username, password, remember);
      onDone();
    } catch (e2) { setErr(e2.message); }
    setBusy(false);
  };

  return (
    <Center mih="100dvh" p="md" bg="var(--mantine-color-default-hover)">
      <Card w={400} maw="100%" p="xl" radius="lg" shadow="md">
        <form onSubmit={submit}>
          <Stack gap="md">
            <Stack gap={6} align="center">
              <div className="brand-mark" style={{ width: 44, height: 44 }}><IconSend size={22} /></div>
              <Title order={3}>SUpload</Title>
              <Text size="sm" c="dimmed" ta="center">
                {needsSetup ? "Tạo tài khoản quản trị đầu tiên" : "Đăng nhập để tiếp tục"}
              </Text>
            </Stack>
            {needsSetup && (
              <Alert variant="light" icon={<IconShieldCheck size={18} />} py="xs">
                <Text size="xs">
                  Nhập <b>mã thiết lập</b> in trong log máy chủ (dòng <Code>Mã thiết lập</Code>, xem bằng <Code>docker compose logs app</Code>).
                  Mã này để người lạ không chiếm được trang của bạn.
                </Text>
              </Alert>
            )}
            {needsSetup && <TextInput label="Mã thiết lập" value={code} onChange={(e) => setCode(e.currentTarget.value)} required autoComplete="off" />}
            <TextInput label="Tên đăng nhập" value={username} onChange={(e) => setUsername(e.currentTarget.value)} required autoComplete="username" autoFocus={!needsSetup} />
            <PasswordInput label="Mật khẩu" value={password} onChange={(e) => setPassword(e.currentTarget.value)} required
              autoComplete={needsSetup ? "new-password" : "current-password"} description={needsSetup ? "Ít nhất 8 ký tự" : undefined} />
            {needsSetup && <PasswordInput label="Nhập lại mật khẩu" value={password2} onChange={(e) => setPassword2(e.currentTarget.value)} required autoComplete="new-password" />}
            {!needsSetup && <Checkbox label="Ghi nhớ đăng nhập 30 ngày" checked={remember} onChange={(e) => setRemember(e.currentTarget.checked)} />}
            {err && <Alert color="red" variant="light" py="xs" data-testid="auth-error"><Text size="sm">{err}</Text></Alert>}
            <Button type="submit" loading={busy} leftSection={<IconLock size={16} />} fullWidth>
              {needsSetup ? "Tạo tài khoản và vào" : "Đăng nhập"}
            </Button>
            {!needsSetup && <Text size="xs" c="dimmed" ta="center">Quên mật khẩu? Nhờ quản trị viên đặt lại, hoặc xem mục <Anchor size="xs" href="https://github.com/NgoSon285/SUpload#quên-mật-khẩu" target="_blank">Quên mật khẩu</Anchor> trong README.</Text>}
          </Stack>
        </form>
      </Card>
    </Center>
  );
}

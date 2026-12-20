<?php
// Booking form handler: sends the request to the Telegram group and by e-mail.
// Settings live in config.php next to this file (not in the site archive).
header('Content-Type: application/json; charset=utf-8');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"ok":false}'; exit; }
$cfg = @include __DIR__ . '/config.php';
if (!is_array($cfg)) { http_response_code(500); echo '{"ok":false,"err":"config"}'; exit; }

// honeypot: real people leave this field empty
if (!empty($_POST['website'])) { echo '{"ok":true}'; exit; }

// simple rate limit: 5 requests per IP per 10 minutes
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$rl = sys_get_temp_dir() . '/mh_rl_' . md5($ip);
$hits = array_filter(explode(',', (string)@file_get_contents($rl)), fn($t) => $t && $t > time() - 600);
if (count($hits) >= 5) { http_response_code(429); echo '{"ok":false,"err":"rate"}'; exit; }
$hits[] = time(); @file_put_contents($rl, implode(',', $hits));

function f($k, $max = 300) { return trim(mb_substr(strip_tags((string)($_POST[$k] ?? '')), 0, $max)); }
$name = f('name', 80); $phone = f('phone', 30); $pet = f('pet', 120); $service = f('service', 60);
$from = f('date_from', 20); $to = f('date_to', 20); $msg = f('message', 1000); $page = f('page', 200);
if ($name === '' || !preg_match('/^[0-9 +()\-]{7,20}$/', $phone)) { http_response_code(400); echo '{"ok":false,"err":"fields"}'; exit; }

$lines = ["🐾 Нова заявка з сайту", "👤 $name", "📞 $phone"];
if ($service !== '') $lines[] = "🛎 $service";
if ($pet !== '') $lines[] = "🐶 $pet";
if ($from !== '' || $to !== '') $lines[] = "📅 $from — $to";
if ($msg !== '') $lines[] = "💬 $msg";
if ($page !== '') $lines[] = "🔗 $page";
$text = implode("\n", $lines);

$sent = false;
if (!empty($cfg['tg_token']) && !empty($cfg['tg_chat_id'])) {
  $ctx = stream_context_create(['http' => ['method' => 'POST', 'timeout' => 8,
    'header' => "Content-Type: application/x-www-form-urlencoded\r\n",
    'content' => http_build_query(['chat_id' => $cfg['tg_chat_id'], 'text' => $text, 'disable_web_page_preview' => 1])]]);
  $r = @file_get_contents('https://api.telegram.org/bot' . $cfg['tg_token'] . '/sendMessage', false, $ctx);
  $sent = $r && (json_decode($r, true)['ok'] ?? false);
}
if (!empty($cfg['mail_to'])) {
  $host = preg_replace('/[^a-z0-9.\-]/i', '', $_SERVER['HTTP_HOST'] ?? 'minihotel.com.ua');
  $hdr = "From: =?UTF-8?B?" . base64_encode('Сайт Міні Отелю') . "?= <noreply@$host>\r\nContent-Type: text/plain; charset=utf-8";
  $sent = @mail($cfg['mail_to'], '=?UTF-8?B?' . base64_encode("Заявка: $name, $phone") . '?=', $text, $hdr) || $sent;
}
echo json_encode(['ok' => $sent]);

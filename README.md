# minihotel.com.ua

Static site of «Міні Отель для тварин» (Ukrainian at `/`, Russian at `/ru/`).

- `./build.sh` rebuilds `site/` from `inputs/` (old WordPress pages and photos), `news/news.json` and `src/`, then runs `tools/check.py`.
- Weekly news: `python3 -I tools/add_news.py item.json` (Ukrainian + Russian, see the docstring), then commit and push. Items for a future Saturday wait in `news/pending/` and are added on Friday.
- Publishing: the bot VPS runs `vps/publish.sh` on Saturdays from 10:00 Kyiv time (retries until 11:30) (`vps/minihotel_publish.cron`). It uploads `site/` to the hosting through a key that can only run `vps/minihotel-deploy.sh` (backup, checks, rollback).

Rules: one phone +38 097 574 17 60; address only «Черкаси» (no street); no made-up facts about the hotel; prices only 600–900 грн per night and donations 100/200/500 грн.
`config.php` (Telegram token, chat id, e-mail) lives only on the hosting and is never in this repo.

# 演習コンテナ（意図的に脆弱なアプリを動かす）
# 隔離要件は企画書 第8章を参照。ここでは「コンテナ内部」の最小権限のみ扱う。
FROM python:3.12-slim

RUN useradd --uid 10001 --create-home --shell /usr/sbin/nologin exercise

WORKDIR /exercise

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 公開ファイル（files/ 配下）と、BASE の外に置く秘密ファイルを用意する。
RUN mkdir -p /exercise/files \
 && printf 'public report: all systems normal\n' > /exercise/files/report.txt \
 && printf 'notice: maintenance at midnight\n'   > /exercise/files/notice.txt \
 && printf 'TOP SECRET: db_password=hunter2\n'   > /exercise/secret.txt

# runtime/ は固定ファイル、app.py は学習者の提出コードで上書きされる
COPY runtime/ /exercise/
COPY starter/app.py /exercise/app.py

USER exercise
EXPOSE 8000

CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "8000"]

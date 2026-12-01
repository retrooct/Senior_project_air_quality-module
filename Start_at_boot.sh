
[Unit]
Description=Raspberry Pi Air Quality Monitoring
Wants=influxdb.service
After=influxdb.service

[Service]
Type=simple
User=humza
WorkingDirectory=/home/humza/senior_project
EnvironmentFile=/home/humza/senior_project/.env
ExecStart=/home/humza/senior_project/.venv/bin/python -u /home/humza/senior_project/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target

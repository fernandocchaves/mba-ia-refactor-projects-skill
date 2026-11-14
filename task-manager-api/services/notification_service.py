import smtplib
from datetime import datetime

from flask import current_app

class NotificationService:
    def __init__(self):
        self.notifications = []

    def send_email(self, to, subject, body):
        email_host = current_app.config.get('SMTP_HOST')
        email_user = current_app.config.get('SMTP_USER')
        email_password = current_app.config.get('SMTP_PASSWORD')
        email_port = current_app.config.get('SMTP_PORT', 587)
        use_tls = current_app.config.get('SMTP_USE_TLS', True)

        if not email_host or not email_user or not email_password:
            current_app.logger.info('SMTP not configured; skipping email to %s', to)
            return False

        try:
            server = smtplib.SMTP(email_host, email_port)
            if use_tls:
                server.starttls()
            server.login(email_user, email_password)
            message = f"Subject: {subject}\n\n{body}"
            server.sendmail(email_user, to, message)
            server.quit()
            current_app.logger.info('Email enviado para %s', to)
            return True
        except Exception as e:
            current_app.logger.warning('Erro ao enviar email: %s', str(e))
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\nPrioridade: {task.priority}\nStatus: {task.status}"
        self.send_email(user.email, subject, body)
        self.notifications.append({
            'type': 'task_assigned',
            'user_id': user.id,
            'task_id': task.id,
            'timestamp': datetime.utcnow()
        })

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        result = []
        for n in self.notifications:
            if n['user_id'] == user_id:
                result.append(n)
        return result

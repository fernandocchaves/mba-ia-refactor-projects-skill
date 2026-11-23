"""Envio de notificacoes por email.

Sem estado em memoria: cada chamada usa a configuracao da app atual. A lista
`self.notifications` de instancia global (crescia a cada task) foi removida.
"""

import smtplib

from flask import current_app


def send_email(to, subject, body):
    config = current_app.config
    host, user, password = config.get('SMTP_HOST'), config.get('SMTP_USER'), config.get('SMTP_PASSWORD')

    if not host or not user or not password:
        current_app.logger.info('SMTP nao configurado; email nao enviado')
        return False

    try:
        with smtplib.SMTP(host, config.get('SMTP_PORT', 587)) as server:
            if config.get('SMTP_USE_TLS', True):
                server.starttls()
            server.login(user, password)
            server.sendmail(user, to, f"Subject: {subject}\n\n{body}")
        current_app.logger.info('Email de notificacao enviado')
        return True
    except (smtplib.SMTPException, OSError) as error:
        current_app.logger.warning('Erro ao enviar email: %s', error)
        return False


def notify_task_assigned(user, task):
    subject = f"Nova task atribuída: {task.title}"
    body = (
        f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
        f"Prioridade: {task.priority}\nStatus: {task.status}"
    )
    return send_email(user.email, subject, body)

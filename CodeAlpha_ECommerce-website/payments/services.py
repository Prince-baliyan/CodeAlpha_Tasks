import base64
import hashlib
import hmac
import json
import os
import urllib.request
from decimal import Decimal
from typing import Optional

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.utils import timezone


def get_razorpay_settings():
    return {
        'key_id': os.getenv('RAZORPAY_KEY_ID', '').strip(),
        'key_secret': os.getenv('RAZORPAY_KEY_SECRET', '').strip(),
        'currency': os.getenv('RAZORPAY_CURRENCY', 'INR').strip(),
    }


def create_razorpay_order(order, payment):
    config = get_razorpay_settings()
    if not config['key_id'] or not config['key_secret']:
        return {'success': False, 'error': 'Razorpay credentials are not configured.'}

    amount = int((payment.amount or order.grand_total) * Decimal('100'))
    payload = {
        'amount': amount,
        'currency': config['currency'],
        'receipt': order.order_number,
        'notes': {
            'order_id': str(order.id),
            'user': order.user.username,
        },
    }

    auth = f"{config['key_id']}:{config['key_secret']}".encode('utf-8')
    data = json.dumps(payload).encode('utf-8')
    request = urllib.request.Request(
        'https://api.razorpay.com/v1/orders',
        data=data,
        headers={
            'Content-Type': 'application/json',
            'Authorization': 'Basic ' + base64.b64encode(auth).decode('utf-8'),
        },
        method='POST',
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            response_data = json.loads(response.read().decode('utf-8'))
    except Exception as exc:
        return {'success': False, 'error': f'Unable to create Razorpay order: {exc}'}

    if response_data.get('id'):
        return {
            'success': True,
            'order_id': response_data['id'],
            'amount': amount,
            'currency': config['currency'],
        }

    return {'success': False, 'error': response_data.get('error', {}).get('description', 'Unable to create Razorpay order.')}


def verify_razorpay_signature(razorpay_order_id, razorpay_payment_id, razorpay_signature):
    secret = os.getenv('RAZORPAY_KEY_SECRET', '').strip()
    if not secret:
        return False
    payload = f'{razorpay_order_id}|{razorpay_payment_id}'.encode('utf-8')
    expected_signature = hmac.new(secret.encode('utf-8'), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_signature, razorpay_signature)


def send_email(subject, recipient, template_name, context, attachments=None):
    if not recipient:
        return None
    html_content = render_to_string(template_name, context)
    text_content = strip_tags(html_content)
    message = EmailMultiAlternatives(
        subject,
        text_content,
        settings.DEFAULT_FROM_EMAIL,
        [recipient],
    )
    message.attach_alternative(html_content, 'text/html')
    for attachment in attachments or []:
        message.attach(*attachment)
    return message.send()


def send_welcome_email(user):
    return send_email(
        subject='Welcome to Cartify',
        recipient=user.email,
        template_name='emails/welcome.html',
        context={'user': user},
    )


def send_order_confirmation_email(order):
    if not order.shipping_email:
        return None
    context = {'order': order}
    attachments = []
    pdf_content = build_invoice_pdf(order)
    if pdf_content:
        attachments.append(('invoice.pdf', pdf_content, 'application/pdf'))
    return send_email(
        subject=f'Order confirmation for {order.order_number}',
        recipient=order.shipping_email,
        template_name='emails/order_confirmation.html',
        context=context,
        attachments=attachments,
    )


def send_payment_status_email(order, status, payment_method='cod'):
    if not order.shipping_email:
        return None
    context = {'order': order, 'status': status, 'payment_method': payment_method}
    return send_email(
        subject=f'Payment {status.title()} for {order.order_number}',
        recipient=order.shipping_email,
        template_name='emails/payment_status.html',
        context=context,
    )


def send_shipping_update_email(order):
    if not order.shipping_email:
        return None
    context = {'order': order}
    return send_email(
        subject=f'Your order {order.order_number} has a new shipping update',
        recipient=order.shipping_email,
        template_name='emails/shipping_update.html',
        context=context,
    )


def build_invoice_pdf(order):
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    except ImportError:
        return None

    buffer = []

    def _build_pdf():
        from io import BytesIO
        pdf_buffer = BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = [
            Paragraph('Cartify Invoice', styles['Title']),
            Spacer(1, 12),
            Paragraph(f'Order Number: {order.order_number}', styles['Heading2']),
            Paragraph(f'Customer: {order.shipping_name}', styles['BodyText']),
            Paragraph(f'Email: {order.shipping_email}', styles['BodyText']),
            Spacer(1, 12),
        ]

        items = [['Item', 'Qty', 'Price']]
        for item in order.items.all():
            items.append([item.product.name, str(item.quantity), f'₹{item.total_price}'])
        table = Table(items, hAlign='LEFT')
        table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ])
        )
        story.append(table)
        story.append(Spacer(1, 12))
        story.append(Paragraph(f'Grand Total: ₹{order.grand_total}', styles['Heading3']))
        doc.build(story)
        return pdf_buffer.getvalue()

    return _build_pdf()

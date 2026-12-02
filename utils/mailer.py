import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from icecream import ic

def get_smtp_connection():
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    
    if not smtp_user or not smtp_password:
        return None, None
    
    server = smtplib.SMTP(smtp_server, smtp_port)
    server.starttls()
    server.login(smtp_user, smtp_password)
    return server, smtp_user

def send_order_confirmation_email(to_email: str, user_name: str, order_id: int, products: list, total_amount: float, address: str, payment_method: str = "Online Payment"):
    """
    Sends a rich, luxury HTML order confirmation & payment success email to the customer.
    """
    server, smtp_user = get_smtp_connection()
    if not server:
        ic("SMTP credentials not configured. Mocking order confirmation email.")
        return True

    msg = MIMEMultipart('alternative')
    msg['From'] = f"Sling Bag Studio <{smtp_user}>"
    msg['To'] = to_email
    msg['Subject'] = f"Order #{order_id} Confirmed – Payment Successful"

    # Build products table rows HTML
    product_rows = ""
    for p in products:
        title = p.get('title', 'Handcrafted Sling Bag')
        qty = p.get('quantity', 1)
        price = p.get('price', 0)
        total = p.get('total_price', price * qty)
        images = p.get('image_urls', [])
        img_src = images[0] if images and len(images) > 0 else "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=200"

        product_rows += f"""
        <tr>
            <td style="padding: 14px 0; border-bottom: 1px solid #f1f5f9;">
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="width: 60px; vertical-align: middle;">
                            <img src="{img_src}" alt="{title}" width="54" height="54" style="border-radius: 12px; object-fit: cover; border: 1px solid #e2e8f0; display: block;" />
                        </td>
                        <td style="padding-left: 14px; vertical-align: middle;">
                            <div style="font-size: 14px; font-weight: 700; color: #0f172a;">{title}</div>
                            <div style="font-size: 12px; color: #64748b; margin-top: 2px;">Quantity: {qty} × ₹{price:,.0f}</div>
                        </td>
                        <td style="text-align: right; vertical-align: middle; font-size: 14px; font-weight: 800; color: #0f172a;">
                            ₹{total:,.0f}
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
        """

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Order Confirmation #{order_id}</title>
    </head>
    <body style="margin: 0; padding: 0; background-color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f8fafc; padding: 30px 15px;">
            <tr>
                <td align="center">
                    <table width="100%" cellpadding="0" cellspacing="0" style="max-width: 600px; background-color: #ffffff; border-radius: 24px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.05); border: 1px solid #e2e8f0;">
                        
                        <!-- Header Banner -->
                        <tr>
                            <td style="background-color: #000000; padding: 32px 30px; text-align: center;">
                                <div style="display: inline-block; font-size: 20px; font-weight: 900; color: #ffffff; letter-spacing: 2px;">
                                    SLING<span style="font-weight: 300; color: #94a3b8;">BAG</span>
                                </div>
                                <div style="margin-top: 16px; display: inline-block; background-color: #10b981; color: #ffffff; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 1.5px; padding: 5px 14px; border-radius: 50px;">
                                    ✓ Payment Successful
                                </div>
                                <h1 style="color: #ffffff; font-size: 24px; font-weight: 800; margin: 16px 0 6px 0; letter-spacing: -0.5px;">Thank you for your order!</h1>
                                <p style="color: #94a3b8; font-size: 14px; margin: 0;">Order #{order_id} is confirmed and scheduled for dispatch.</p>
                            </td>
                        </tr>

                        <!-- Content Section -->
                        <tr>
                            <td style="padding: 30px;">
                                
                                <p style="font-size: 15px; color: #334155; margin-top: 0; line-height: 1.6;">
                                    Hi <strong>{user_name}</strong>,<br>
                                    We've received your payment via <strong>{payment_method}</strong> and our team is preparing your handcrafted sling bag for delivery.
                                </p>

                                <!-- Summary Box -->
                                <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f8fafc; border-radius: 16px; padding: 18px; margin: 24px 0; border: 1px solid #e2e8f0;">
                                    <tr>
                                        <td style="padding-bottom: 10px; border-bottom: 1px solid #e2e8f0;">
                                            <span style="font-size: 11px; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 1px;">Delivery Address</span>
                                            <div style="font-size: 13px; font-weight: 600; color: #0f172a; margin-top: 4px; line-height: 1.5;">{address}</div>
                                        </td>
                                    </tr>
                                    <tr>
                                        <td style="padding-top: 10px;">
                                            <span style="font-size: 11px; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 1px;">Payment Method</span>
                                            <div style="font-size: 13px; font-weight: 600; color: #10b981; margin-top: 2px;">⚡ {payment_method} (Verified)</div>
                                        </td>
                                    </tr>
                                </table>

                                <!-- Items Header -->
                                <div style="font-size: 12px; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 10px;">
                                    Ordered Items
                                </div>

                                <!-- Products Table -->
                                <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse: collapse;">
                                    {product_rows}
                                </table>

                                <!-- Total Row -->
                                <table width="100%" cellpadding="0" cellspacing="0" style="margin-top: 20px; padding-top: 14px; border-top: 2px solid #0f172a;">
                                    <tr>
                                        <td style="font-size: 16px; font-weight: 800; color: #0f172a;">Total Paid:</td>
                                        <td style="text-align: right; font-size: 20px; font-weight: 900; color: #0f172a;">₹{total_amount:,.0f}</td>
                                    </tr>
                                    <tr>
                                        <td colspan="2" style="font-size: 12px; color: #10b981; font-weight: 700; padding-top: 4px;">
                                            ✓ Free Insured Express Delivery Included
                                        </td>
                                    </tr>
                                </table>

                                <!-- CTA Button -->
                                <div style="text-align: center; margin-top: 32px;">
                                    <a href="http://localhost:5173/orders" style="display: inline-block; background-color: #000000; color: #ffffff; text-decoration: none; font-size: 13px; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; padding: 14px 32px; border-radius: 50px; box-shadow: 0 4px 15px rgba(0,0,0,0.2);">
                                        Track Order Live →
                                    </a>
                                </div>

                            </td>
                        </tr>

                        <!-- Footer -->
                        <tr>
                            <td style="background-color: #f1f5f9; padding: 20px 30px; text-align: center; border-top: 1px solid #e2e8f0;">
                                <p style="font-size: 12px; color: #64748b; margin: 0;">
                                    Questions? Contact our team at <a href="mailto:{smtp_user}" style="color: #0f172a; font-weight: 700; text-decoration: none;">{smtp_user}</a>
                                </p>
                                <p style="font-size: 11px; color: #94a3b8; margin: 6px 0 0 0;">
                                    © 2026 Sling Bag Studio. All rights reserved.
                                </p>
                            </td>
                        </tr>

                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """

    msg.attach(MIMEText(html_content, 'html'))

    try:
        server.sendmail(smtp_user, to_email, msg.as_string())
        server.quit()
        ic(f"Order confirmation email sent to {to_email} successfully.")
        return True
    except Exception as e:
        ic(f"Failed to send order confirmation email: {e}")
        return False


def send_order_status_update_email(to_email: str, user_name: str, order_id: int, status: str, address: str):
    """
    Sends a sleek notification email when the admin updates an order's status.
    """
    server, smtp_user = get_smtp_connection()
    if not server:
        ic("SMTP credentials not configured. Mocking order status update email.")
        return True

    status_formatted = status.upper()
    status_color = "#3b82f6" if "SHIPPED" in status_formatted else ("#10b981" if "DELIVERED" in status_formatted else "#f59e0b")

    msg = MIMEMultipart('alternative')
    msg['From'] = f"Sling Bag Studio <{smtp_user}>"
    msg['To'] = to_email
    msg['Subject'] = f"Order #{order_id} Update: {status_formatted}"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Order #{order_id} Status Update</title>
    </head>
    <body style="margin: 0; padding: 0; background-color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f8fafc; padding: 30px 15px;">
            <tr>
                <td align="center">
                    <table width="100%" cellpadding="0" cellspacing="0" style="max-width: 550px; background-color: #ffffff; border-radius: 24px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.05); border: 1px solid #e2e8f0;">
                        
                        <!-- Header -->
                        <tr>
                            <td style="background-color: #000000; padding: 28px 24px; text-align: center;">
                                <div style="display: inline-block; font-size: 18px; font-weight: 900; color: #ffffff; letter-spacing: 2px;">
                                    SLING<span style="font-weight: 300; color: #94a3b8;">BAG</span>
                                </div>
                                <h2 style="color: #ffffff; font-size: 22px; font-weight: 800; margin: 12px 0 0 0;">Shipment Status Update</h2>
                            </td>
                        </tr>

                        <!-- Content -->
                        <tr>
                            <td style="padding: 30px;">
                                <p style="font-size: 15px; color: #334155; margin-top: 0;">
                                    Hi <strong>{user_name}</strong>,
                                </p>
                                <p style="font-size: 14px; color: #475569; line-height: 1.6;">
                                    There's an update regarding your order <strong>#{order_id}</strong>:
                                </p>

                                <!-- Status Pill -->
                                <div style="text-align: center; margin: 24px 0;">
                                    <div style="display: inline-block; background-color: {status_color}; color: #ffffff; font-size: 13px; font-weight: 800; text-transform: uppercase; letter-spacing: 1.5px; padding: 10px 24px; border-radius: 50px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
                                        Status: {status_formatted}
                                    </div>
                                </div>

                                <!-- Address Info -->
                                <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f8fafc; border-radius: 16px; padding: 16px; margin: 20px 0; border: 1px solid #e2e8f0;">
                                    <tr>
                                        <td>
                                            <span style="font-size: 11px; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 1px;">Destination</span>
                                            <div style="font-size: 13px; font-weight: 600; color: #0f172a; margin-top: 4px;">{address}</div>
                                        </td>
                                    </tr>
                                </table>

                                <!-- CTA -->
                                <div style="text-align: center; margin-top: 28px;">
                                    <a href="http://localhost:5173/orders" style="display: inline-block; background-color: #000000; color: #ffffff; text-decoration: none; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; padding: 12px 28px; border-radius: 50px;">
                                        View Live Timeline →
                                    </a>
                                </div>
                            </td>
                        </tr>

                        <!-- Footer -->
                        <tr>
                            <td style="background-color: #f1f5f9; padding: 16px 24px; text-align: center; border-top: 1px solid #e2e8f0;">
                                <p style="font-size: 11px; color: #94a3b8; margin: 0;">
                                    © 2026 Sling Bag Studio. All rights reserved.
                                </p>
                            </td>
                        </tr>

                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """

    msg.attach(MIMEText(html_content, 'html'))

    try:
        server.sendmail(smtp_user, to_email, msg.as_string())
        server.quit()
        ic(f"Order status update email sent to {to_email} successfully.")
        return True
    except Exception as e:
        ic(f"Failed to send status update email: {e}")
        return False

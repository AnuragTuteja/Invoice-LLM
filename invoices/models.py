from django.db import models

class UploadedInvoice(models.Model):
    file = models.FileField(upload_to='invoices/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    raw_text = models.TextField(blank=True, null=True)
    parsed_json = models.JSONField(blank=True, null=True)
    extraction_status = models.CharField(max_length=32, default='pending')
    error_message = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Invoice {self.id} - {self.uploaded_at}"

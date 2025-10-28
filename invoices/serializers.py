from rest_framework import serializers
from .models import UploadedInvoice

class UploadedInvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UploadedInvoice
        fields = ['id','file','uploaded_at','parsed_json','extraction_status','error_message']
        read_only_fields = ['id','uploaded_at','parsed_json','extraction_status','error_message']

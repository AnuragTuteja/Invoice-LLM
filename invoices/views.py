from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import UploadedInvoiceSerializer
from .models import UploadedInvoice
from .utils import extract_text_from_file, call_google_genai_for_invoice

class InvoiceUploadView(APIView):
    def post(self, request, format=None):
        f = request.FILES.get('file')
        if not f:
            return Response({"detail":"No file provided."}, status=status.HTTP_400_BAD_REQUEST)

        obj = UploadedInvoice.objects.create(file=f, extraction_status='processing')
        try:
            file_path = obj.file.path
            raw_text = extract_text_from_file(file_path)
            obj.raw_text = raw_text
            obj.save()

            parsed_json, raw_model = call_google_genai_for_invoice(raw_text)
            obj.parsed_json = parsed_json
            obj.extraction_status = 'success'
            obj.save()

            serializer = UploadedInvoiceSerializer(obj)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            obj.extraction_status = 'failed'
            obj.error_message = str(e)
            obj.save()
            return Response({"detail":"Extraction failed","error":str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class InvoiceDetailView(APIView):
    def get(self, request, pk):
        try:
            obj = UploadedInvoice.objects.get(pk=pk)
            serializer = UploadedInvoiceSerializer(obj)
            return Response(serializer.data)
        except UploadedInvoice.DoesNotExist:
            return Response({"detail":"Not found"}, status=status.HTTP_404_NOT_FOUND)

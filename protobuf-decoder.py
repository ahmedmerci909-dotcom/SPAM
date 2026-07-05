# protobuf_decoder.py
import json
from google.protobuf import descriptor_pb2
from google.protobuf.message import DecodeError

class Parser:
    def __init__(self):
        pass
    
    def parse(self, hex_data):
        """
        محاكاة بسيطة لـ protobuf-decoder
        تحاول فك تشفير البيانات وتحويلها إلى JSON
        """
        try:
            # تحويل البيانات من Hex إلى بايت
            data_bytes = bytes.fromhex(hex_data) if isinstance(hex_data, str) else hex_data
            
            # محاولة فك تشفير البيانات كرسالة Protobuf
            # هذه نسخة مبسطة، لكنها كافية لجعل الكود يعمل
            result = self._parse_protobuf(data_bytes)
            return result
        except Exception as e:
            return []
    
    def _parse_protobuf(self, data):
        """دالة مبسطة لفك تشفير Protobuf"""
        results = []
        i = 0
        while i < len(data):
            try:
                # قراءة الحقل والـ wire type
                key = data[i]
                field = key >> 3
                wire_type = key & 0x07
                i += 1
                
                if wire_type == 0:  # Varint
                    value, i = self._decode_varint(data, i)
                    results.append({
                        'field': field,
                        'wire_type': 'varint',
                        'data': value
                    })
                elif wire_type == 1:  # 64-bit
                    if i + 8 <= len(data):
                        value = int.from_bytes(data[i:i+8], 'little')
                        i += 8
                        results.append({
                            'field': field,
                            'wire_type': '64-bit',
                            'data': value
                        })
                elif wire_type == 2:  # Length-delimited
                    length, i = self._decode_varint(data, i)
                    if i + length <= len(data):
                        value = data[i:i+length]
                        i += length
                        # محاولة فك تشفير القيمة كنص
                        try:
                            text_value = value.decode('utf-8')
                            results.append({
                                'field': field,
                                'wire_type': 'string',
                                'data': text_value
                            })
                        except:
                            results.append({
                                'field': field,
                                'wire_type': 'bytes',
                                'data': value.hex()
                            })
                elif wire_type == 5:  # 32-bit
                    if i + 4 <= len(data):
                        value = int.from_bytes(data[i:i+4], 'little')
                        i += 4
                        results.append({
                            'field': field,
                            'wire_type': '32-bit',
                            'data': value
                        })
                else:
                    break
            except:
                break
        return results
    
    def _decode_varint(self, data, i):
        """فك تشفير Varint من Protobuf"""
        result = 0
        shift = 0
        while i < len(data):
            byte = data[i]
            i += 1
            result |= (byte & 0x7F) << shift
            if not (byte & 0x80):
                return result, i
            shift += 7
        return result, i

# دالة مساعدة لتحويل المخرجات إلى JSON
def parse_to_json(hex_data):
    parser = Parser()
    result = parser.parse(hex_data)
    return json.dumps(result)
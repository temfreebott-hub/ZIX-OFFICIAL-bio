from flask import Flask, request, jsonify
import requests
import json
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder

app = Flask(__name__)

# Protocol buffer setup
_sym_db = _symbol_database.Default()
DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(b'\n\ndata.proto\"\xbb\x01\n\x04\x44\x61ta\x12\x0f\n\x07\x66ield_2\x18\x02 \x01(\x05\x12\x1e\n\x07\x66ield_5\x18\x05 \x01(\x0b\x32\r.EmptyMessage\x12\x1e\n\x07\x66ield_6\x18\x06 \x01(\x0b\x32\r.EmptyMessage\x12\x0f\n\x07\x66ield_8\x18\x08 \x01(\t\x12\x0f\n\x07\x66ield_9\x18\t \x01(\x05\x12\x1f\n\x08\x66ield_11\x18\x0b \x01(\x0b\x32\r.EmptyMessage\x12\x1f\n\x08\x66ield_12\x18\x0c \x01(\x0b\x32\r.EmptyMessage\"\x0e\n\x0c\x45mptyMessageb\x06proto3')

_globals = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR, _globals)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'data_pb2', _globals)

if _descriptor._USE_C_DESCRIPTORS == False:
    DESCRIPTOR._options = None
    _globals['_DATA']._serialized_start = 15
    _globals['_DATA']._serialized_end = 202
    _globals['_EMPTYMESSAGE']._serialized_start = 204
    _globals['_EMPTYMESSAGE']._serialized_end = 218

Data = _sym_db.GetSymbol('Data')
EmptyMessage = _sym_db.GetSymbol('EmptyMessage')

@app.route('/get', methods=['GET'])
def handle_get_request():
    try:
        # Get parameters from query
        uid = request.args.get('uid')
        password = request.args.get('password')
        text = request.args.get('text')

        if not uid or not password:
            return jsonify({"error": "يجب إرسال كل من uid و password"}), 400

        # Step 1: Get JWT from external API
        jwt_api_url = f"https://jwt-zix-and-steve.vercel.app/get?uid={uid}&password={password}"
        jwt_response = requests.get(jwt_api_url)
        
        if jwt_response.status_code != 200:
            return jsonify({"error": "فشل في الحصول على التوكن من السيرفر"}), 400

        # Parse the JSON response to extract the token
        jwt_data = jwt_response.json()
        if 'token' not in jwt_data:
            return jsonify({"error": "رد API غير متوقع - لا يوجد token"}), 400
            
        jwt_token = jwt_data['token']

        # If only JWT is needed (no text provided)
        if not text:
            return jsonify({"message": "تم الحصول على التوكن بنجاح"})

        # Step 2: If text is provided, update bio
        # Encryption setup
        key = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
        iv = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

        # Create and populate the Data message
        data = Data()
        data.field_2 = 17
        data.field_5.CopyFrom(EmptyMessage())
        data.field_6.CopyFrom(EmptyMessage())
        data.field_8 = text
        data.field_9 = 1
        data.field_11.CopyFrom(EmptyMessage())
        data.field_12.CopyFrom(EmptyMessage())

        # Serialize and encrypt the data
        data_bytes = data.SerializeToString()
        padded_data = pad(data_bytes, AES.block_size)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        encrypted_data = cipher.encrypt(padded_data)
        formatted_encrypted_data = ' '.join([f"{byte:02X}" for byte in encrypted_data])

        # Send the encrypted data to the game API
        game_api_url = "https://clientbp.ggblueshark.com/UpdateSocialBasicInfo"
        data_bytes = bytes.fromhex(formatted_encrypted_data.replace(" ", ""))
        headers = {
            "Expect": "100-continue",
            "Authorization": f"Bearer {jwt_token}",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": "OB50",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F Build/RP1A.200720.012)",
            "Host": "clientbp.ggblueshark.com",
            "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip"
        }
        
        game_response = requests.post(game_api_url, headers=headers, data=data_bytes)
        
        if game_response.status_code == 200:
            return jsonify({"message": "تم تغيير البايو بنجاح"})
        else:
            return jsonify({"error": "فشل في تحديث البايو"}), 400

    except Exception as e:
        return jsonify({"error": f"حدث خطأ: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000)
from flask import Flask, render_template
from route import *
from debug_logger import *
from flask import Flask
import socket
# from flask_cors import CORS
app = Flask(__name__)
# CORS(app)

app.secret_key = "secret key"
app.config['MAX_CONTENT_LENGTH'] = 112 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = "/usr/cms/config/uploads"

PRODUCTION = 0

if PRODUCTION:
    PASS_FILE = r"/www/rtu_passwd.txt"
else:
    PASS_FILE = r"rtu_passwd.txt"
   

create_file()
#default()

log_file_path= "web_api_logs.txt"
print("=========setup logger==============================")
setup_logger(log_file_path)
print("=========setup logger==============================")
logerr("testing")

@app.route("/", methods=['GET'])
def home():
    return render_template('index.html')  

app.add_url_rule("/login",  view_func= login, methods=['POST'])
app.add_url_rule("/logout",  view_func= logout, methods=['POST'])
app.add_url_rule("/change/password", view_func= change_password, methods=['POST'])

app.add_url_rule("/general_config", view_func= general_config, methods=['GET'])
app.add_url_rule("/save/general_config", view_func= save_General_Config, methods=['POST'])
app.add_url_rule("/timesynch", view_func= time_synch, methods=['GET'])

app.add_url_rule("/get/port/details", view_func= all_port_details, methods=['GET'])
app.add_url_rule("/save/port/details", view_func= save_port_details, methods=['POST'])

app.add_url_rule("/iocards/config", view_func= Internal_IO_Card_status, methods=['GET'])#light
app.add_url_rule("/io/cardconfig", view_func= GET_IO_card_Config, methods=['GET'])
app.add_url_rule("/save/io/cardconfig", view_func= save_IO_Card_Config, methods=['POST'])
app.add_url_rule("/diagnostic/iocards", view_func= IO_status, methods=['GET'])

app.add_url_rule("/get/modbus/config", view_func= modbus_device, methods=['GET'])
app.add_url_rule("/modbus/register/details", view_func=modbus_register, methods=["POST"])
app.add_url_rule("/save/modbus/config", view_func= save_Modbus_Device_Config, methods=['POST'])
app.add_url_rule("/modbus/map104/details", view_func=modbus_104_details, methods=["POST"])

app.add_url_rule("/get/iec103/config", view_func= IEC103_device, methods=['GET'])
app.add_url_rule("/103/register/details", view_func=IEC_103_register, methods=["POST"])
app.add_url_rule("/103/map104/details", view_func=IEC_103_MAP104_details, methods=["POST"])
app.add_url_rule("/save/iec103/config", view_func= save_iec103_Device_Config, methods=['POST'])

app.add_url_rule("/serport/status", view_func= SerialPort_Device_Status, methods=['GET'])

# app.add_url_rule("/is/save/over", view_func= check_save, methods=['GET'])
app.add_url_rule("/rtu/device/status", view_func= RTU_Device_Status, methods=['GET'])

app.add_url_rule("/port/monitor", view_func= Traffic_Monitor, methods=["GET"])
app.add_url_rule("/iocard/monitor", view_func= Traffic_IOCARD_Monitor, methods=["GET"])
app.add_url_rule("/iec104/monitor", view_func= Traffic_IEC104_Monitor, methods=["GET"])

app.add_url_rule("/details/service", view_func= Service_Info, methods=["GET"])
app.add_url_rule("/log/service", view_func= Log_For_Service, methods=["POST"])
app.add_url_rule("/save/service", view_func= Post_Service_Info, methods=["POST"])


app.add_url_rule("/download/config", view_func= Download_Config, methods=['GET'])
# app.add_url_rule("/download/success", view_func= Delete_Config_File, methods=['GET'])
app.add_url_rule('/upload/config', view_func= Config_Upload, methods=["POST"])
app.add_url_rule("/upload/firmware", view_func= Upload_Firmware, methods=['POST'])
app.add_url_rule("/download/success", view_func= Delete_Config_File, methods=['GET'])

app.add_url_rule("/reboot/rtu2000", view_func= RbootUnit, methods=["GET"])
app.add_url_rule("/get/upstream/status", view_func=upstream_status, methods=["GET"])
app.add_url_rule("/save/excute/script", view_func=comn_save_config, methods=["GET"])

app.add_url_rule("/summary/mapping", view_func=summary_page, methods=["GET"])
app.add_url_rule("/save/ip/excute/script", view_func=ip_save_config, methods=["GET"])

app.add_url_rule("/get/all/ioa", view_func=ioa_validation, methods=["GET"])

app.add_url_rule("/get/port/status", view_func=port_status, methods=["GET"])


app.add_url_rule("/get/upstream", view_func=upstream_summary_of_status, methods=["GET"])
app.add_url_rule("/get/ipsec/status", view_func=status_of_ppp_modem_ipsec, methods=["GET"])
app.add_url_rule("/get/network/details", view_func=network_details, methods=["GET"])


app.add_url_rule("/upload/tls/files", view_func=upload_TLS, methods=["POST"])
app.add_url_rule("/get/tls/data", view_func=getlist_TLS, methods=["GET"])

#mod-tcp
app.add_url_rule("/modtcp/dev/status", view_func=mod_tcp_summary_status, methods=["GET"])
app.add_url_rule("/modtcp/serial/status", view_func=serial_modtcp_status, methods=["POST"])
app.add_url_rule("/modtcp/dev/details", view_func=mod_tcp_device_details, methods=["GET"])
app.add_url_rule("/modtcp/reg/details", view_func=mod_tcp_reg_details, methods=["POST"])
app.add_url_rule("/modtcp/104/details", view_func=modtcp_104_details, methods=["POST"])

app.add_url_rule("/save/modtcp/dev/details", view_func=save_mod_tcp_devices, methods=["POST"])
app.add_url_rule("/save/ioa_validation", view_func=save_ioa_validation, methods=["POST"])

 
 

# app.add_url_rule("/vpn/cfg", view_func=vpn_cfg, methods=["GET"])

# def socket_handling(HOST,PORT):
#     try:
#         server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#         server_socket.bind((HOST, PORT))
#         server_socket.listen(1)
#         print("Server listening on port",PORT)

#     except OSError as e:
#         if e.errno == 98:  # errno 98 is for "Address already in use"
#             print("Port  is already in use.",PORT)
#             # You can either exit the program or try a different port
#             sys.exit(1)
#         else:
#             # Handle other OSError exceptions
#             print("Error:",e)
#             sys.exit(1)

#     while True:
#         # Accept connections and handle them
#         connection, address = server_socket.accept()

print("------------------------>>>",__name__)
if __name__ == '__main__':
    fn="main()"
    try:
      
        app.config['TEMPLATES_AUTO_RELOAD'] = False
        app.run(host='0.0.0.0', port=80, debug=False)
        logger("---------------apppppp running-----------------")
       
    except Exception as e:
       
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        # socket_handling("0.0.0.0",80)
        logerr("---------------------------------")

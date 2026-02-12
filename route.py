import redis, json, sys, os
from os.path import exists
from flask import Response, request
from werkzeug.utils import secure_filename
from debug_logger import *
import tarfile
import hashlib
import time
from datetime import datetime
from flask import Response
import json
from default_val import *

fm_upload_folder= "/usr/cms/firmware/uploads/"
upload_folder = "/usr/cms/config/uploads/"
download_file= r"/static/temp/RTU2000.cfg"
# TLS_folder= "./usr/cms/TLS/uploads/"

TLS_folder= "/usr/cms/ssl_files/"

CONF_VALIDATION = 1
ser_err= json.dumps({"status":"server error"})

log_file_path= "/usr/cms/log/logs.txt"

def set_up_redis():
    fn= "set_up_redis()"
    try:
        return redis.Redis(host= "127.0.0.1", port= 6379, decode_responses=  True)
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
        
redis_cli=  set_up_redis()


login_ = {
    "Admin": "AdminCMS321",
    "Operator": "operator",
    "Super Admin":"softel123",
    "Upload Config":"Softel@123",
    "Upload Firmware":"Softel@123",
    "Upload TLS":"Softel@123"
}



def difference(start,end,fn):
    var1 = datetime.strptime(str(start), "%Y-%m-%d %H:%M:%S.%f")
    var2 = datetime.strptime(str(end), "%Y-%m-%d %H:%M:%S.%f")
    time_difference = var2 - var1
    print(" {}  Time difference: {}".format(fn,time_difference) )

def create_file():
    fn= "create_file()"
    global login_, ser_err, path
    try:
        download_folder= "/www/static/temp/"

        if not os. path. isdir(download_folder):
            os. makedirs(download_folder)
     
        if not os. path. isdir("/usr/cms/firmware/uploads/"):
            os. makedirs("/usr/cms/firmware/uploads/") 

        if not os. path. isdir("/usr/cms/log/"):
            os. makedirs("/usr/cms/log/") 
            
            with open(log_file_path, 'w') as file:
                pass
     
        if not exists('/www/login_encrypt.txt'):  
   
            with open('/www/login_temp.txt', 'w') as file:
                json.dump(login_, file)
                file.close() #sanjay ++
                os.system('openssl aes-256-cbc -e -k cms -in /www/login_temp.txt -out /www/login_encrypt.txt')
                os.system('rm /www/login_temp.txt')

        if not exists('/www/service_info.txt'):
            with open("/www/service_info.txt",'w') as file:
                json.dump([], file)

        return 0
    except Exception as e:
       
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
   

def save_main_log():
    fn = "save_main_log()"
    global login_
    try:
   
        with open('/www/login_temp.txt', 'w') as file:
            json.dump(login_, file)
            file.close() 
            os.system('openssl aes-256-cbc -e -k cms -in /www/login_temp.txt -out /www/login_encrypt.txt')
            os.system('rm -R /www/login_temp.txt')

        return 0
    
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return 1
  
def _MOD_Parse_File_Data(data, limit):
    fn= "_MOD_Parse_File_Data()"
    global ser_err
    try:
        flag= 0
        msg_list= []

        for list_ in data:
            if len(list_) != 5:
                continue
      
            time_val= list_[3]
            time_val_len= len(time_val)
       
            if time_val_len == 13:
                sec= int(time_val)/1000
            else:
                sec= time.time()
          
            ts= datetime.fromtimestamp(sec).strftime("%d/%m/%Y %H:%M:%S")
       
            if int(time_val) > limit or flag:
                flag=1
                dict_= {"ID" : time_val , "PORT_ID": int(list_[1])+1,"DEVICE_ID" : list_[2], "TIMESTAMP" : ts, "FRAME" : list_[4] , "DIRECTION" : list_[0], "MSG_TYPE":""}
                msg_list.append(dict_)

        return msg_list
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
  
def _103_Parse_File_Data(data, limit):
    fn= "_103_Parse_File_Data()"
    global ser_err
    try:
        flag= 0
        msg_list= []

        for list_ in data:
            if len(list_) != 5:
                continue
            time_val= list_[3]
            time_val_len= len(time_val)

            if time_val_len >= 13:
                sec= int(time_val)/1000
            else:
                sec= time.time()
                logerr("Invalid time stamp received from server. Given time: {}".format(time_val))

            ts= datetime.fromtimestamp(sec).strftime("%d/%m/%Y %H:%M:%S")
        
            if int(time_val) > limit or flag:
                flag=1
                dict_= {"ID" : time_val , "PORT_ID": int(list_[1])+1,"DEVICE_ID" : list_[2], "TIMESTAMP" : ts, "FRAME" : list_[4] , "DIRECTION" : list_[0], "MSG_TYPE":""}
                msg_list.append(dict_)
                
        return msg_list
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
  
def _IO_Parse_File_Data(data, limit):
    fn= "_IO_Parse_File_Data()"
    global ser_err
    try:
        flag= 0
        msg_list= []

        for list_ in data:
            if len(list_) != 4:
                continue

            time_val= list_[2]
            time_val_len= len(time_val)

            if time_val_len == 13:
                sec= int(time_val)/1000
            else:
                sec= time.time()
         
            ts= datetime.fromtimestamp(sec).strftime("%d/%m/%Y %H:%M:%S")

            if int(time_val) > limit or flag:
                flag=1
                dict_= {"ID" : time_val , "CARD_ID" : list_[1], "TIMESTAMP" : ts, "FRAME" : list_[3] , "DIRECTION" : list_[0], "MSG_TYPE":""}
                msg_list.append(dict_)

        return msg_list
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
   
def _IEC104_Parse_File_Data(data, limit):
    fn = "_IEC104_Parse_File_Data()"
    global ser_err
    try:
        flag = 0
        msg_list = []

        for list_ in data:
            if len(list_) != 4:
                continue

            time_val = list_[2]
            time_val_len = len(time_val)

            if time_val_len >= 13:
                sec = int(time_val)/1000
            else:
                sec = time.time()
                logerr(
                    "Invalid time stamp received from server. Given time: {}".format(time_val))

            ts = datetime.fromtimestamp(sec).strftime("%d/%m/%Y %H:%M:%S")
            if int(time_val) > limit or flag:
                flag = 1
                dict_ = {"ID": time_val, "IP": list_[1], "TIMESTAMP": ts, "FRAME": list_[
                    3], "DIRECTION": list_[0], "MSG_TYPE": ""}
              
                msg_list.append(dict_)

        return msg_list
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

def IEC103_Device_Config_function(port, num_dev):
    fn= "IEC103_Device_Config()"
    global redis_cli, ser_err
    try:
      
        dev_details= []

        dnp3_index= 1
        for no in range(1, num_dev+1):
            dev_key= "PORT_{}_103DEV_{}_CFG_DS".format(port, no)
            device= redis_cli.hgetall(dev_key)
       
            if device!={}:

                device_cfg_resp= {

                "loc_name": device["loc_name"],
                "enable_device": device["enable_device"],
                "dev_id": device["slave_id"],
                "resp_timeout": device["resp_timeout"],
                "retries": device["retries"],
                "num_points": device["num_pts"],
                "link_add": device["link_addr"],
                "asdu_add": device["asdu_addr"]

            }
                if device["num_pts"] != "":
                    num_points= int(device["num_pts"])
                else:
                    num_points= 0
            
                reg_details= []
                for pts_no in range(1, int(num_points)+1):
                
                    if redis_cli.hexists(dev_key,"asdu_type_{}".format(pts_no))!=False:
                        asdu_type= device["asdu_type_{}".format(pts_no)]
                        reg_dict= {
                
                        "asdu_name": device["asdu_name_{}".format(pts_no)],
                        "asdu_type": asdu_type,
                        "funtion_type": device["fn_type_{}".format(pts_no)],
                        "info_num": device["info_num_{}".format(pts_no)],
                        "no_of_points": device["num_pts_{}".format(pts_no)],}

                        dnp3_index +=1
                        reg_details.append(reg_dict)
            
                device_cfg_resp["reg_details"]= reg_details
                dev_details.append(device_cfg_resp)
        return dev_details

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)

def Modbus_Status1(port, num_dev,dev_id):
    fn= "Modbus_Status()"
    global redis_cli, ser_err
    try:
    
        main_dict = {}
        dev_status = []
        val = {}

        port = None
        args = request.args

        if args != {} and 'port' in args:
            if args['port'] != "":
                port = args.get('port')
            else:
                ser_err["status"] = "Error port number is not given!"
                return Response(ser_err, mimetype='application/json', status=400)
            
        if not port in ["1", "2"]:
            ser_err["status"] = "Given port number is invalid."
            return Response(ser_err, mimetype='application/json', status=400)

        device = redis_cli.hgetall("SERIAL_PORT_{}_CFG".format(port))
        status=redis_cli.hgetall("MODBUS_DEV_STATUS")
        status1=redis_cli.hmget("MODBUS_DEV_STATUS","port_{}_dev_{}_comm_status".format(port,m_id),"port_{}_dev_{}_reg_{}_val".format(port,dev_id,idx),"num_regs_{}_{}_{}".format(port,dev_id,idx))
        print(status1)
        if dev_id!="0":
            dev_det=redis_cli.hgetall("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id))
    
        main_dict["port"] = port
        main_dict["num_dev"] = num_dev
        var=0
        for m_id in range(1, int(num_dev)+1):
            meter = {}
            
            if device["enable_device_{}".format(m_id)]=="1":
                var=var+1
                meter["dev_name"] = device["dev_name_{}".format(m_id)]
                meter["dev_id"] = m_id
                meter["status"] = status.get("port_{}_dev_{}_comm_status".format(port,m_id),"0")
                meter["num_vals"] = device["num_points_{}".format(m_id)]
                mod_vals = []
                  
                if m_id==int(dev_id) or dev_id=="0":
                    if dev_id=="0":
                        dev_id=m_id
                        # check= redis_cli.exists("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id))
                        # if check==0:
                        # dev_det=redis_cli.hgetall("SERIAL_PORT_MODBUS_MET_{}_NEW_CFG".format(dev_id))
                        # else:
                        dev_det=redis_cli.hgetall("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id))
                        # print("============================dev_det",dev_det)

                    if dev_det=={} or dev_det==None:
                        return "No Records Found"
                    for idx in range(1, int(meter["num_vals"])+ 1):
                        val = {}
                        val["name"] = dev_det["name_id_{}".format(idx)]
                        val["func_type"] =dev_det["func_type_{}".format(idx)]
                            
                        if int( val["func_type"]) in [1, 2]:
                            bin_val= format(int(status.get("port_{}_dev_{}_reg_{}_val".format(port,dev_id,idx),0)), '08b')
                            val_list= []
                            for indx in range(1, int(status.get("num_regs_{}_{}_{}".format(port,dev_id,idx),"0"))+1):
                                val_list.append(bin_val[0-indx])
                                val["val"]= val_list
                        else:
                            val["val"] = status.get ("port_{}_dev_{}_reg_{}_val".format(port,dev_id,idx),0)
                        
                        mod_vals.append(val)
                   
                meter["reg_val"] = mod_vals
                dev_status.append(meter)
                    
        if dev_status==[]:
            return "No Records Found"
 
        main_dict["dev_status"] = dev_status
        main_dict["dev_type"]="Modbus"
        main_dict["status"] = "found"
        resp = main_dict
        return (resp)


        # main_dict = {}
        # dev_status = []
        # val = {}

        # port = None
        # args = request.args

        # if args != {} and 'port' in args:
        #     if args['port'] != "":
        #         port = args.get('port')
        #     else:
        #         ser_err["status"] = "Error port number is not given!"
        #         return Response(ser_err, mimetype='application/json', status=400)
            
        # if not port in ["1", "2"]:
        #     ser_err["status"] = "Given port number is invalid."
        #     return Response(ser_err, mimetype='application/json', status=400)

        # # device = redis_cli.hget("SERIAL_PORT_{}_CFG".format(port))
       
        # # status=redis_cli.hgetall("MODBUS_DEV_STATUS")
     
        # # if dev_id!="0":
        # #     dev_det=redis_cli.hgetall("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id))
    
        # main_dict["port"] = port
        # main_dict["num_dev"] = num_dev
        # var=0
        # for m_id in range(1, int(num_dev)+1):
        #     meter = {}
        #     com_status=redis_cli.hget("MODBUS_DEV_STATUS","port_{}_dev_{}_comm_status".format(port,m_id))
        #     enable_device=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"enable_device_{}".format(m_id))
        #     dev_name=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"dev_name_{}".format(m_id))
        #     num_points=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"num_points_{}".format(m_id))
        #     if enable_device=="1":
        #         var=var+1
        #         meter["dev_name"] = dev_name
        #         meter["dev_id"] = m_id
        #         meter["status"] = com_status or "0"
        #         meter["num_vals"] = num_points
        #         mod_vals = []
                  
        #         if m_id==int(dev_id) or dev_id=="0":
        #             if dev_id=="0":
        #                 dev_id=m_id
        #                 # check= redis_cli.exists("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id))
        #                 # if check==0:
        #                 # dev_det=redis_cli.hgetall("SERIAL_PORT_MODBUS_MET_{}_NEW_CFG".format(dev_id))
        #                 # else:
        #                 # dev_det=redis_cli.hgetall("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id))
        #                 # print("============================dev_det",dev_det)

        #             # if dev_det=={} or dev_det==None:
        #             #     return "No Records Found"
        #             for idx in range(1, int(meter["num_vals"])+ 1):
        #                 name=redis_cli.hget("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id),"name_id_{}".format(idx))
        #                 func_type=redis_cli.hget("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id),"func_type_{}".format(idx))
        #                 val = {}
        #                 val["name"] = name
        #                 val["func_type"] =func_type
        #                 _bin_val=redis_cli.hget("MODBUS_DEV_STATUS","port_{}_dev_{}_reg_{}_val".format(port,dev_id,idx))
        #                 num_reg=redis_cli.hget("MODBUS_DEV_STATUS","num_regs_{}_{}_{}".format(port,dev_id,idx))  
        #                 if int( val["func_type"]) in [1, 2]:
        #                     bin_val= _bin_val
        #                     val_list= []
        #                     for indx in range(1, int(num_reg)+1):
        #                         val_list.append(bin_val[0-indx])
        #                         val["val"]= val_list
        #                 else:
        #                     val["val"] = _bin_val or 0
                        
        #                 mod_vals.append(val)
                   
        #         meter["reg_val"] = mod_vals
        #         dev_status.append(meter)
                    
        # if dev_status==[]:
        #     return "No Records Found"
 
        # main_dict["dev_status"] = dev_status
        # main_dict["dev_type"]="Modbus"
        # main_dict["status"] = "found"
        # resp = main_dict
        # return (resp)

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
def Modbus_Status1(port, num_dev,dev_id):
    fn= "Modbus_Status()"
    global redis_cli, ser_err
    try: 

        if dev_id=="0":
            dev_id="1"
        num_points=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"num_points_{}".format(dev_id))
        if num_points==None:
           num_points=0
        main_dict=[]
        for idx in range(1, int(num_points)+ 1):
            name=redis_cli.hget("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id),"name_id_{}".format(idx))
            func_type=redis_cli.hget("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id),"func_type_{}".format(idx))
            val = {}
            val["name"] = name
            val["func_type"] =func_type
            _bin_val=redis_cli.hget("MODBUS_DEV_STATUS","port_{}_dev_{}_reg_{}_val".format(port,dev_id,idx))
            num_reg=redis_cli.hget("MODBUS_DEV_STATUS","num_regs_{}_{}_{}".format(port,dev_id,idx))  
            if int( val["func_type"]) in [1, 2]:
                bin_val= _bin_val
                val_list= []
                for indx in range(1, int(num_reg or 0)+1):
                    val_list.append(bin_val[0-indx])
                    val["val"]= val_list
            else:
                val["val"] = _bin_val or 0
            
            main_dict.append(val)
        return({"status":"found", "details": main_dict})
      

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
def Modbus_Status(port, num_dev,dev_id):
    fn= "Modbus_Status()"
    global redis_cli, ser_err
    try:
        if dev_id=="0":
            dev_id="1"
        num_points=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"num_points_{}".format(dev_id))
        if num_points==None:
           num_points=0
        main_dict=[]
        for idx in range(1, int(num_points)+ 1):
            name,func_type=redis_cli.hmget("PORT_{}_MODBUS_DEV_{}_CFG".format(port,dev_id),"name_id_{}".format(idx),"func_type_{}".format(idx))
            _bin_val,num_reg=redis_cli.hmget("MODBUS_DEV_STATUS","port_{}_dev_{}_reg_{}_val".format(port,dev_id,idx),"num_regs_{}_{}_{}".format(port,dev_id,idx))
            val = {}
            val["name"] = name
            val["func_type"] =func_type
            if int( val["func_type"]) in [1, 2]:
                bin_val= format(int(_bin_val or 0),'08b')
                val_list= []
                for indx in range(1, int(num_reg)+1):
                    val_list.append(bin_val[0-indx])
                    val["val"]= val_list
            else:
                val["val"] = _bin_val or 0
            
            main_dict.append(val)
        print(main_dict)
        return({"status":"found", "details": main_dict})
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
def IEC103_Status(port, num_dev,dev_id):
    fn= "IEC103_Status()"
    global redis_cli, ser_err
    try:


        num_vals=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"num_points_{}".format(dev_id))
        reg_val= []
        for pts_no in range(1, int(num_vals)+1):

            num_objs,name_id,asdu_type,func_type,info_num=redis_cli.hmget("PORT_{}_IEC103_DEV_{}_CFG".format(port,dev_id),"num_objs_{}".format(pts_no),"asdu_name_{}".format(pts_no),"asdu_type_{}".format(pts_no),"fn_type_{}".format(pts_no),"info_num_{}".format(pts_no))
            val_dict= {}
            num_pts= int(num_objs)
            val_dict["name"]= name_id
            val_dict["num_pts"]= num_pts
            val_dict["asdu_type"]=asdu_type
            val_dict["func_type"]= func_type
            val_dict["info_num"]= info_num
            val_list= []
            for val_no in range(1, num_pts+1):
                status=redis_cli.hget("IEC103_DEV_STATUS","port_{}_dev_{}_asdu_{}_obj_{}_val".format(port,dev_id,pts_no, val_no))
                val_int=status
                val_list.append(val_int)

            val_dict["val"]= val_list
            reg_val.append(val_dict)
    
        return({"status":"found", "details": reg_val})


     
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)

def comn_save_config():
    fn = "comn_save_config()"
    try:
        
        os.system("/usr/cms/bin/save_config.sh")
        
        return Response(json.dumps({"status":"success"}), mimetype='application/json')
       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

# def IEC103_Status1(port, num_dev,dev_id):
#     fn= "IEC103_Status()"
#     global redis_cli, ser_err
#     try:


#         num_vals=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"num_points_{}".format(dev_id))
#         reg_val= []
#         for pts_no in range(1, int(num_vals)+1):

#             reg=redis_cli.hmget("PORT_{}_IEC103_DEV_{}_CFG".format(port,dev_id),"num_objs_{}".format(pts_no),"asdu_name_{}".format(pts_no),"asdu_type_{}".format(pts_no),"fn_type_{}".format(pts_no),"info_num_{}".format(pts_no))
#             print(reg)
#             val_dict= {}

        
#             num_pts= int(reg[0])

#             val_dict["name"]= reg[1]
#             val_dict["num_pts"]= num_pts
#             val_dict["asdu_type"]=reg[2]
#             val_dict["func_type"]= reg[3]
#             val_dict["info_num"]= reg[4]
#             val_list= []
#             for val_no in range(1, num_pts+1):
#                 status=redis_cli.hget("IEC103_DEV_STATUS","port_{}_dev_{}_asdu_{}_obj_{}_val".format(port,dev_id,pts_no, val_no))
#                 val_int=status
#                 val_list.append(val_int)

#             val_dict["val"]= val_list
#             reg_val.append(val_dict)
    
#         return({"status":"found", "details": reg_val})


     
#         # main_dict= {}
        
#         # main_dict["port"]= port
#         # main_dict["num_dev"]= num_dev
        
#         # main_dev_status= []
      
#         # status=redis_cli.hgetall("IEC103_DEV_STATUS")
#         # device=redis_cli.hgetall("SERIAL_PORT_{}_CFG".format(port))
#         # if dev_id!="0":
#         #     reg=redis_cli.hgetall("PORT_{}_IEC103_DEV_{}_CFG".format(port,dev_id))
    
#         # for dev_no in range(1, num_dev +1):
          
#         #     if device["enable_device_{}".format(dev_no)]=="1":
                  
#         #             dev_status= {}
                
#         #             dev_status["status"]= status.get("port_{}_dev_{}_comm_status".format(port,dev_no),"0") #correctiomn
#         #             dev_status["dev_name"]= device["dev_name_{}".format(dev_no)]
#         #             dev_status["num_vals"]= int(device["num_points_{}".format(dev_no)]) 
#         #             dev_status["dev_id"]= dev_no
                    
                
#         #             reg_val= []
#         #             if dev_no==int(dev_id) or dev_id=="0":
#         #                 if dev_id=="0":
#         #                     dev_id=dev_no
#         #                     # check= redis_cli.exists("PORT_{}_IEC103_DEV_{}_CFG".format(port,dev_id))
#         #                     # if check==0:
#         #                     #     reg=redis_cli.hgetall("SERIAL_PORT_103_DEV_{}_NEW_CFG".format(dev_id))
#         #                     # else:
#         #                     reg=redis_cli.hgetall("PORT_{}_IEC103_DEV_{}_CFG".format(port,dev_id))
#         #                 for pts_no in range(1, dev_status["num_vals"]+1):
#         #                     val_dict= {}
                        
#         #                     num_pts= int(reg["num_objs_{}".format(pts_no)])

#         #                     val_dict["name"]= reg["asdu_name_{}".format(pts_no)]
#         #                     val_dict["num_pts"]= num_pts
#         #                     val_dict["asdu_type"]=reg["asdu_type_{}".format(pts_no)]
#         #                     val_dict["func_type"]= reg["fn_type_{}".format(pts_no)]
#         #                     val_dict["info_num"]= reg["info_num_{}".format(pts_no)]
#         #                     val_list= []
#         #                     for val_no in range(1, num_pts+1):
                        
#         #                         val_int=status.get("port_{}_dev_{}_asdu_{}_obj_{}_val".format(port,dev_id,pts_no, val_no),"0")
#         #                         val_list.append(val_int)

#         #                     val_dict["val"]= val_list
#         #                     reg_val.append(val_dict)
                    
#         #             dev_status["reg_val"]= reg_val
#         #             main_dev_status.append(dev_status)
                    
#         # if main_dev_status==[]:
#         #     return "No Records Found"
    
#         # main_dict["dev_status"]= main_dev_status
#         # main_dict["dev_type"]= "IEC103"
#         # main_dict["status"]= "found"
     
#         # return main_dict
#     except Exception as e:
#         logerr("---------------------------------")
#         exc_type, exc_obj, exc_tb = sys.exc_info()
#         logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
#         logerr("---------------------------------")
#         return Response(ser_err, mimetype='application/json', status= 400)

def comn_save_config():
    fn = "comn_save_config()"
    try:
        
        os.system("/usr/cms/bin/save_config.sh")
        
        return Response(json.dumps({"status":"success"}), mimetype='application/json')
       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

def ip_save_config():
    fn = "ip_save_config()"
    try:
       
        os.system("/usr/cms/bin/apply_ip_changes.sh")
        return Response(json.dumps({"status":"success"}), mimetype='application/json')

       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

def Traffic_MOD_Monitor(port,uniq_id):
    fn= "Traffic_MOD_Monitor()"
    global ser_err
   
    try:
        Lines = []
        main_dict = {"status": "found", "proto": "modbus"}
        args = request.args

        if "id" in args:
            pass
        uniq_id = int(args["id"])
        port = int(args["port"]) 

        if not port in [1, 2]:
         
            return {"status": "failed","proto": "modbus"}

        if exists("/usr/cms/log/mod_rtu_packets_{}.log".format(port)):
            with open('/usr/cms/log/mod_rtu_packets_{}.log'.format(port), 'r') as file:
                Lines = [x.strip().split('\t') for x in file]

        if Lines != []:
            msg_details = _MOD_Parse_File_Data(Lines, uniq_id)
            main_dict["msg_details"] = msg_details
            return main_dict

        if exists("/usr/cms/log/mod_rtu_packets_{}_bak.log".format(port)):
            with open('/usr/cms/log/mod_rtu_packets_{}_bak.log'.format(port), 'r') as file2:
                Lines = [x.strip().split('\t') for x in file2]

        if Lines != []:
            msg_details = _MOD_Parse_File_Data(Lines, uniq_id)
            main_dict["msg_details"] = msg_details
            resp = json.dumps(main_dict)
            return main_dict
        else:
            # resp = json.dumps({"status": "failed","proto": "modbus"})
            return {"status": "failed","proto": "modbus"}

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
   
def Traffic_103_Monitor(port,uniq_id):
    fn= "Traffic_103_Monitor()"
    global ser_err
    try:
       
        Lines = []
        main_dict = {"status": "found", "proto": "iec103"}

        uniq_id = uniq_id
        port = port 

        if not port in [1, 2]:
            return {"status": "failed", "proto": "iec103"}

        if exists("/usr/cms/log/iec103_proc_packet_{}.log".format(port)):
            with open('/usr/cms/log/iec103_proc_packet_{}.log'.format(port), 'r') as file:
           
                Lines = [x.strip().split('\t') for x in file]
            
        if Lines != []:
            msg_details = _103_Parse_File_Data(Lines, uniq_id)

            main_dict["msg_details"] = msg_details

            return main_dict

        if exists("/usr/cms/log/iec103_proc_packet_{}_bkup.log".format(port)):
            with open('/usr/cms/log/iec103_proc_packet_{}_bkup.log'.format(port), 'r') as file2:
                Lines = [x.strip().split('\t') for x in file2]

        if Lines != []:
          
            msg_details = _103_Parse_File_Data(Lines, uniq_id)
            main_dict["msg_details"] = msg_details
            return main_dict
        else:
            return {"status": "NO DATA" ,"proto": "iec103"}


    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)

def upstream_decode(key):
    fn="upstream_decode"
    try:
        if key=="":
            return 0

        sec = datetime.fromtimestamp( float(int(key)/ 1000.0) )
        return sec
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)
 
def format_time(seconds):
    days = seconds // (24 * 3600)
    seconds %= (24 * 3600)
    hours = seconds // 3600
    seconds %= 3600
    minutes = seconds // 60
    seconds %= 60
    
    time_parts = []
    if days:
        if days==1:
            time_parts.append("{}day".format(days))
        else:
            time_parts.append("{}days".format(days))
    if hours:
        time_parts.append("{}hr".format(hours))
    if minutes:
        time_parts.append("{}m".format(minutes))
    if seconds:
        time_parts.append("{}s".format(seconds))
   
    return ' '.join(time_parts)
    
def login():
    global ser_err
    fn= "login()"
    try:
        logger("---------------apppppp running-----------------")
        start=datetime.now()
        if request.method == 'POST':
            os.system('openssl aes-256-cbc -d -k cms -in /www/login_encrypt.txt -out /www/login_temp.txt')
            with open('/www/login_temp.txt', 'r') as file:
                    file_data= file.read()
             
          
            os.system('rm -R /www/login_temp.txt')

            pswd= json.loads(file_data)
            # print("------------------login----------------------",pswd)
            login_dict= json.loads(request.data)
            user_name= login_dict["username"]
            given_pswd= login_dict["password"]
        
        if user_name == "Admin" or user_name == "admin":
            if pswd["Admin"]== given_pswd:
                login_dict["status"]= "success"
            else:
                login_dict["status"]= "Login failed. Incorrect password."
                
        elif user_name == "Operator" or user_name == "operator":
            if pswd["Operator"] == given_pswd:
                login_dict["status"]= "success"
            else:
                login_dict["status"]= "Login failed. Incorrect password."
                
        elif user_name == "Super Admin" or user_name == "Super Admin":
            if pswd["Super Admin"] == given_pswd:
                login_dict["status"]= "success"
            else:
                login_dict["status"]= "Login failed. Incorrect password."
                
        elif user_name == "Upload Config" :
            if pswd["Upload Config"] == given_pswd:
                login_dict["status"]= "success"
            else:
                login_dict["status"]= "failed. Incorrect password."
        
        elif user_name == "Upload Firmware" :
            if pswd["Upload Firmware"] == given_pswd:
                login_dict["status"]= "success"
            else:
                login_dict["status"]= "failed. Incorrect password."
            
        else:
            login_dict["status"]= "Login failed. Incorrect username."
        
        resp= json.dumps(login_dict)
        end=datetime.now()
        difference(start,end,fn)
        
        return Response(resp, mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
      
def logout ():
    fn="logout"
    try:
        start=datetime.now()
        if request.method == 'POST':
            os.system('openssl aes-256-cbc -d -k cms -in /www/login_encrypt.txt -out /www/login_temp.txt')
            with open('/www/login_temp.txt', 'r') as file:
                file_data= file.read()
                file.close() 
            os.system('rm -R /www/login_temp.txt')

            pswd= json.loads(file_data)

            login_dict= json.loads(request.data)
            user_name= login_dict["username"]
    
          
        if user_name == "Admin" or user_name == "admin":
           
                login_dict["status"]= "success"
         
        elif user_name == "Operator" or user_name == "operator":
           
                login_dict["status"]= "success"
        
        elif user_name == "Super Admin" or user_name == "super admin":
           
                login_dict["status"]= "success"    
        else:
            login_dict["status"]= "Login failed. Incorrect username."
        
        resp= json.dumps(login_dict)
        end=datetime.now()
        difference(start,end,fn)
        return Response(resp, mimetype='application/json') 
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
 
def change_password():
    fn = "Post_Login()"
    try:
        start=datetime.now()
        global login_, ser_err
        
        login_dict = json.loads(request.data)
        user_name = login_dict["user_name"]
        old_pw = login_dict["old_pw"]
        new_pw = login_dict["new_pw"]

        os.system('openssl aes-256-cbc -d -k cms -in /www/login_encrypt.txt -out /www/login_temp.txt')
        with open('/www/login_temp.txt', 'r') as file:
            file_data = file.read()
            file.close()
            os.system('rm -R /www/login_temp.txt') 
            pswd = json.loads(file_data)

        if user_name =="Admin":
            if pswd["Admin"] == old_pw:
                login_["Admin"] = new_pw
                if not save_main_log():
                    login_dict["status"] = "success"
                else:
                    login_dict["status"] = "Server error! Password not updated."
            else:
                login_dict["status"] = "Opps! Invalid Password."
                
        
        elif user_name =="Operator":
            if pswd["Operator"] == old_pw:
                login_["Operator"]= new_pw
                if not save_main_log():
                  
                    login_dict["status"]= "success"
                else:
                    login_dict["status"]= "Server error! Password not updated."
            else:
                login_dict["status"] = "Opps! Invalid Password."
                
        elif user_name == "Super Admin":
            if pswd["Super Admin"] == old_pw:
                login_["Super Admin"]= new_pw
                if not save_main_log():
                  
                    login_dict["status"]= "success"
                else:
                    login_dict["status"]= "Server error! Password not updated."
            else:
                login_dict["status"] = "Opps! Invalid Password."

        resp = json.dumps(login_dict)
        end=datetime.now()
        difference(start,end,fn)
        return Response(resp, mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)
 
def general_config():
    fn = "general_config()"
    global redis_cli, ser_err
    try:
        start=datetime.now()
        main_dict = {}

        contents = ["GENERAL_CFG", "ETHERNET_CFG",
                    "NTP_CFG", "GPRS_CFG", "IEC104_CFG","VPN_CFG"]
        
        for content in contents:
            _dict = redis_cli.hgetall(content)
            # print(content,_dict)

            if content=="IEC104_CFG":
                content="iec104_cfg"
                
            if _dict != None:
                
                if content == "GENERAL_CFG":
                    _dict["rtu_loc"] = _dict.get("rtu_loc","")
                    content="general_config"
                    main_dict[content] = _dict

                elif content == "ETHERNET_CFG":
                    eth_cfg = {}
                    for idx in range(1, 3):
                        cfg = {
                            "eth{}_subnetmask".format(idx): _dict.get("eth{}_net_mask".format(idx), ""),
                            "enable_eth{}".format(idx): _dict.get("eth{}_default_gw_enable".format(idx), 0),
                            "neweth{}_ip".format(idx): _dict.get("eth{}_ip_addr".format(idx), ""),
                            "eth{}_gw".format(idx): _dict.get("eth{}_gateway".format(idx), ""),
                            "eth{}_ip".format(idx): _dict.get("eth{}_old_ip_addr".format(idx), ""),
                        }

                        eth_cfg["eth{}_cfg".format(idx)] = cfg
                    main_dict["eth_cfg"] = eth_cfg
                    continue
                

                elif content == "NTP_CFG":
                    # if _dict["ntp_sync_status"]!="success":
                    if _dict.get("ntp_sync_status","key not found")!="success":
                        val=""
                    else:
                        val= datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                  
                    redis_cli.hset(name="NTP_CFG", key= "ntp_sync_time", value= val)
                    ntp_cfg = { "last_sync_time":val,
                               "interval":_dict["interval"]
                           }
                    for idx in range(1, 3):
                    
                        cfg = {
                            "ntp{}_port".format(idx): _dict.get("ntp{}_port".format(idx),""),
                            "enable_ntp{}".format(idx): _dict.get("enable_ntp{}".format(idx),""),
                            "ntp{}_server_ip".format(idx): _dict.get("ntp{}_server_ip".format(idx),"")
                        }
                        ntp_cfg["ntp{}_cfg".format(idx)] = cfg
                
                    main_dict["ntp_cfg"] = ntp_cfg
                    continue
                

                elif content == "GPRS_CFG":
                    gprs_cfg = {}
                    sim_1_enable=None
                    sim_2_enable=None
                    
                    for idx in range(1, 3):
                        temp= "sim_{}_enable".format(idx)
                        temp =_dict["enable_sim{}".format(idx)]
                        if idx==1:
                            sim_1_enable=temp
                        elif idx==2:
                            sim_2_enable=temp
                       
                        cfg = {
                            "apn": _dict.get("sim{}_apn".format(idx), ""),
                            "phoneno": _dict.get("sim{}_dial_num".format(idx), ""),
                            "username": _dict.get("sim{}_user".format(idx), ""),
                            "password": _dict.get("sim{}_pass".format(idx), ""),
                        }
                        gprs_cfg["sim{}_cfg".format(idx)] = cfg
               
                    if sim_1_enable=="0" and sim_2_enable=="0":
                        sim_enable="3"
                    elif sim_1_enable=="1" and sim_2_enable=="0":
                        sim_enable="0"
                    elif sim_1_enable=="0" and sim_2_enable=="1":
                        sim_enable="1"
                    elif sim_1_enable=="1" and sim_2_enable=="1":
                        sim_enable="2"
                        
                    gprs_cfg["enable"] = _dict.get("enable_ping", False)        # default False
                    gprs_cfg["num_ping"] = _dict.get("num_pings", 4)           # default 4 pings
                    gprs_cfg["interval"] = _dict.get("ping_int", 60)           # default 60 seconds
                    gprs_cfg["ip"] = _dict.get("ping_ip_addr1", "0.0.0.0")     # default IP
                    gprs_cfg["enable_gprs"] = _dict.get("enable_gprs", True)
                    gprs_cfg["sim_enable"] = sim_enable
                    main_dict["gprs_cfg"] = gprs_cfg
                    continue
                elif content == "iec104_cfg":
                    print(content)
                    dict_104={ 
                    "station_addr":_dict["station_addr"],
                    "cyc_int":_dict["cyc_int"],
                    "cot_size":_dict["cot_size"],
                    "ioa_size":_dict["ioa_size"],
                    "tsta_enable":_dict["tsta_enable"],
                    "tsta_start_addr":_dict["tsta_start_addr"],
                    "port_no":_dict["port_no"],
                    "dev_status_ioa":_dict["dev_status_ioa"],
                    "t1":_dict["t1"],
                    "t2":_dict["t2"],
                    "t3":_dict["t3"],
                    "enable_tls":_dict["enable_tls"],
                
                   }
                    main_dict["iec104_cfg"] = dict_104
                    
                else:  
                    main_dict[content] = _dict
                

        main_dict["status"] = "found"
        resp = json.dumps(main_dict)
        # print("===general config =============",resp)
        end=datetime.now()
        difference(start,end,fn)
        return Response(resp, mimetype='application/json')
    
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

def save_General_Config():
    fn = "Post_General_Config()"
    global redis_cli, ser_err, post_resp
    try:
     
        start=datetime.now()
        err_resp = {}
        main_dict = {}
        main_dict = json.loads(request.data)

        # print("======main dict======",main_dict)
       
        if main_dict["status"] == "found":
            del main_dict["status"]
    
            for key, content in main_dict.items():
            
                if content != None or content != {}:

                    if key == "eth_cfg":

                        cfg = {}
                        for idx in range(1, 3):
                            eth_cfg = content["eth{}_cfg".format(idx)]

                            cfg["eth{}_default_gw_enable".format(
                                idx)] = eth_cfg["enable_eth{}".format(idx)]
                            cfg["eth{}_ip_addr".format(
                                idx)] = eth_cfg["neweth{}_ip".format(idx)]
                            cfg["eth{}_old_ip_addr".format(
                                idx)] = eth_cfg["neweth{}_ip".format(idx)]

                            cfg["eth{}_net_mask".format(
                                idx)] = eth_cfg["eth{}_subnetmask".format(idx)]
                         
                            cfg["eth{}_gateway".format(
                                idx)] = eth_cfg["eth{}_gw".format(idx)]

                        redis_cli.hmset(name="ETHERNET_CFG", mapping=cfg)
                        continue

                    elif key == "ntp_cfg":

                        ntp_cfg = {}
                        for idx in range(1, 3):
                            ntp_cfg = content["ntp{}_cfg".format(idx)]
                            # print(ntp_cfg)
                            ntp_cfg["interval"]=content["interval"]

                            redis_cli.hmset(name= "NTP_CFG", mapping= ntp_cfg)

                        continue

                    elif key == "gprs_cfg":
                        
                        if content["sim_enable"]=="0":
                            sim1_enable="1"
                            sim2_enable="0"
                        if content["sim_enable"]=="1":
                            sim1_enable="0"
                            sim2_enable="1"
                        if content["sim_enable"]=="2":
                            sim1_enable="1"
                            sim2_enable="1"
                        if content["sim_enable"]=="3":
                            sim1_enable="0"
                            sim2_enable="0"

                        cfg = {}
                        for idx in range(1, 3):
                            gprs_cfg = content["sim{}_cfg".format(idx)]

                            cfg["enable_ping"] = content["enable"]
                            cfg["num_pings"] = content["num_ping"]
                            cfg["ping_int"] = content["interval"]
                            cfg["ping_ip_addr1"] = content["ip"]
                            cfg["enable_gprs"] = content["enable_gprs"]

                            cfg["sim{}_apn".format(idx)] = gprs_cfg["apn"]
                            cfg["sim{}_dial_num".format(idx)] = gprs_cfg["phoneno"]
                            cfg["sim{}_user".format(idx)] = gprs_cfg["username"]
                            cfg["sim{}_pass".format(idx)] = gprs_cfg["password"]
                        
                            if idx==1:
                                cfg["enable_sim{}".format(idx)] = sim1_enable
                            elif idx==2:
                                cfg["enable_sim{}".format(idx)] = sim2_enable
                        
                        redis_cli.hmset(name="GPRS_CFG", mapping=cfg)
                        continue

                    elif key == "iec104_cfg":
                        redis_cli.hmset(name="IEC104_CFG", mapping=content)

                    elif key == "general_config":
                        content["rtu_loc"] = content.pop("rtu_loc")
                        redis_cli.hmset(name="GENERAL_CFG", mapping=content)
                    else:
                        
                          redis_cli.hmset(name=key, mapping=content)
            

        else:
            err_resp["status"] = "Invalid data received!"
            resp = json.dumps(err_resp)
            return Response(resp, mimetype='application/json')
        end=datetime.now()
        difference(start,end,fn)
        return Response( json.dumps({"status": "success"}), mimetype='application/json')
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

def time_synch():
    fn= "time_synch()"
    global redis_cli, ser_err
    try:
        start=datetime.now()
        os.system("/usr/cms/bin/ntp_client")

        time.sleep(1.5)
        status= redis_cli.hget(name= "NTP_CFG", key= "ntp_sync_status")

        main_dict= {}
        if status == "success":

            val= datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            redis_cli.hset(name= "NTP_CFG", key= "ntp_sync_time", value= val)
            main_dict["last_sync_time"]= val
        
        main_dict["status"]= status
    
        resp = json.dumps(main_dict)
        end=datetime.now()
        difference(start,end,fn)
        return Response(resp, mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

def all_port_details():
    fn="all_port_details"
    try: 
        start=datetime.now()
        br_dict = {"0": "300", "1": "600", "2": "1200", "3": "2400", "4": "4800", "5": "9600", "6": "19200", "7": "38400", "8": "57600", "9": "115200"}
        parity = {"0": "None", "1": "Odd", "2": "Even"}
      
        num_ports=2
     
        if num_ports==0:
            return Response({"status":"not found"}, mimetype='application/json')
     
        port_list=[{}]
        for port in range (1,int(num_ports)+1):
            
            if redis_cli.exists("SERIAL_PORT_{}_CFG".format(port))==0:
                port_pr="port_{}_info".format(port)
                det={   
                    port_pr:{ 
                            "port":port,
                            "port_type":"",
                            "serial_info":{
                            "parity": "Even",
                            "enable_port": "1",
                            "stopbits": "1",
                            "databits":"8",
                            "baudrate":"9600"
                                        } 
                            }
                    }
                port_list[0].update(det)
            else:
        
                port_detail=redis_cli.hgetall("SERIAL_PORT_{}_CFG".format(port))
                port_pr="port_{}_info".format(port)
                
                if  port_detail.get("device_type","")=="1":
                    port_type="modbus"
                elif  port_detail.get("device_type","")=="2":
                    port_type="iec103"
                else:
                    port_type=""
                
                det={   
                    port_pr:{ 
                    "port": port,
                    "port_type": port_type,
                    "serial_info": {
                    "parity": parity.get(port_detail.get("parity"), "None"),            
                    "enable_port": port_detail.get("enable_port", False),               
                    "stopbits": port_detail.get("stopbits", 1),                         
                    "databits": port_detail.get("databits", 8),                         
                    "baudrate": br_dict.get(port_detail.get("baudrate"), 9600) 
                        } }}
                port_list[0].update(det)
        port_list[0]["status"]="found"
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps(port_list[0]), mimetype='application/json')
     
    except Exception as e:
        print("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        print("---------------------------------")
        return Response(ser_err, mimetype ='application/json')      
def save_port_details():
    fn='save_port_details'
    try:
       
        start=datetime.now()
        input= json.loads(request.data)
        count_modbus=0
        count_103=0
        # print("______________________________________",input)
        br_dict = {"300": 0, "600": 1,  "1200": 2,  "2400": 3,  "4800": 4,
                       "9600": 5, "19200": 6,  "38400": 7,  "57600": 8,  "115200": 9}
        parity = {"None": 0, "Odd": 1, "Even": 2}
        cfg_err = {"status": ""}
        
        for idx in input:
         
            if idx!="status":
          
                if not input[idx]["serial_info"]["baudrate"] in list(br_dict.keys()):
           
                    cfg_err["status"] = "Invalid baudrate given"
                    return Response(json.dumps(cfg_err), mimetype='application/json', status=400)
                else:
                   input[idx]["serial_info"]["baudrate"] = br_dict[input[idx]["serial_info"]["baudrate"]]
 
        
                if not input[idx]["serial_info"]["parity"] in list(parity.keys()):
             
                    cfg_err["status"] = "Invalid parity given"
                    return Response(json.dumps(cfg_err), mimetype='application/json', status=400)
 
                else:
                    input[idx]["serial_info"]["parity"] = parity[input[idx]["serial_info"]["parity"]]
 
                if not input[idx]["serial_info"]["databits"] in ["7", "8"]:
                    cfg_err["status"] = "Invalid databits given"
                    return Response(json.dumps(cfg_err), mimetype='application/json', status=400)
 
                if not  input[idx]["serial_info"]["stopbits"] in ["1", "2"]:
                    cfg_err["status"] = "Invalid stopbits given"
                    return Response(json.dumps(cfg_err), mimetype='application/json', status=400)
                if input[idx]["port_type"]=="modbus":
                    count_modbus=count_modbus+1
                    
                    port_type="1"
                elif input[idx]["port_type"]=="iec103":
                    port_type="2"
                    count_103=count_103+1
                else:
                    port_type=""
                
                port_det={
                        'port': input[idx]["port"], 
                        'device_type': port_type,
                        'parity': input[idx]["serial_info"]["parity"], 
                        'enable_port': input[idx]["serial_info"]["enable_port"],
                        'stopbits':  input[idx]["serial_info"]["stopbits"],
                        'databits':  input[idx]["serial_info"]["databits"], 
                        'baudrate': input[idx]["serial_info"]["baudrate"],
                       
                        }
                redis_cli.hmset("SERIAL_PORT_{}_CFG".format(input[idx]["port"]),port_det)
        redis_cli.hmset("IEC103_APP_DETAILS", {"num_ports": count_103})
        redis_cli.hmset("MODBUS_DETAILS", {"num_ports": count_modbus})
        redis_cli.hmset("SERIAL_PORT_CFG", {"num_modbus_ports": count_modbus,"num_iec103_ports":count_103})
        end=datetime.now()
        difference(start,end,fn)
        
        return Response(json.dumps({"status":"success"}), mimetype='application/json')
       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
def Internal_IO_Card_status():
    fn= "Internal_IO_Card_status"
    global ser_err
    try:
        


        start=datetime.now()
        main_dict= {}
        details_list=[]
 
        num_cards= redis_cli.hget(name="IO_CARDS_CFG", key="num_cards")
        
        card_details=redis_cli.hgetall(name="IO_CARDS_STATUS")
        
       

        
        main_dict["num_cards"]= int(num_cards)

        if card_details!={}:
            for pts_no in range(1, int(num_cards)+1):
                card={}
                card["comm_status"]= card_details.get("card_{}_comm_status".format(pts_no),"0")
            
                if card_details.get("card_{}_type".format(pts_no),"")== "0":
                    card["card_type"]= "DI"
                elif card_details.get("card_{}_type".format(pts_no),"")== "1":
                    card["card_type"]= "DO"
                elif card_details.get("card_{}_type".format(pts_no),"")== "2":
                    card["card_type"]= "AI"
                else:
                    card["card_type"]= "cant identify"
                
                card["card_id"]= pts_no
                details_list.append(card)    
            
            main_dict["card_details"]= details_list
        
            main_dict["status"]= "found"
            resp= json.dumps(main_dict)
            end=datetime.now()
            difference(start,end,fn)
       
           

            return Response(resp, mimetype='application/json')
        else:
            main_dict["status"]= "not found"
            return Response(  main_dict , mimetype='application/json')
       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)


def GET_IO_card_Config():
    fn = "def GET_IO_card_Config"
    global redis_cli, ser_err
    try:
        start=datetime.now()
        args = request.args
        card_no=args.get("card_no")
        card_type=args.get("card_type")
       
        dictname="CARD{}".format(card_no)
        final_dict={}  
        card__details = redis_cli.hgetall("IO_CARD_{}_CFG".format(card_no))
        if card__details.get("card_type","")=="1":
            config="DO"
        elif card__details.get("card_type","")=="0":
            config="DI"
        elif card__details.get("card_type","")=="2":
            config="AI"
        else:
            config=""
        print("===================1========================",card_type,card__details.get("card_type",""))
        if card_type!=config:
            print("======================2=====================",card_type,card__details.get("card_type",""))
            if card_type=="DI":
                dict_name="dig_input"
            elif card_type=="DO" or card_type=="AI":
                dict_name="dig_output"
            final_dict={"CARD{}".format(card_no):{"card_id":card_no,"num_pts":"0","card_type":card_type,dict_name:[]}}
            return Response(json.dumps(final_dict), mimetype='application/json')
        map_details=redis_cli.hgetall("IEC104_IO_CARDS_MAP_CFG")
        if card__details!={} and map_details!={}:
            
            final_dict["card_id"] = card__details.get("card_id","")
            final_dict["num_pts"] = card__details.get("num_points","")
            dig_list=[]
            for idx in range(1, int(card__details.get("num_points",0))+1):
                
                dig_dict={
                "enable": card__details.get("enable_{}".format(idx),""),
                "send_sms": card__details.get("send_sms_{}".format(idx),""),
                "name_id":card__details.get("name_id_{}".format(idx),""),
                "map104_config_details":{}}
            
                if card__details.get("card_type","") == "DI" or card__details.get("card_type","")== "0":
                    # config_card_type= "DI"
                    dict_name="dig_input"
                    # print("===================1========================",card_type,config_card_type)
                    # if card_type!=config_card_type:
                    #     print("======================2=====================",card_type,config_card_type)
                    #     final_dict={"CARD{}".format(card_no):{"card_id":card_no,"num_pts":"0","card_type":config_card_type,dict_name:[]}}
                    #     return Response(json.dumps(final_dict), mimetype='application/json')
                  
                    if  map_details.get("data_type_{}_{}".format(card_no,idx),"") == "1":
                        map_details["data_type_{}_{}".format(card_no,idx)]= "SI"
                    elif  map_details.get("data_type_{}_{}".format(card_no,idx),"") == "2":
                        map_details["data_type_{}_{}".format(card_no,idx)]= "DI"
                    else:
                         map_details["data_type_{}_{}".format(card_no,idx)]= "none"
                    final_dict["card_type"] = "DI"
                    dig_dict["unique_key"]="{}_{}".format(card_no,idx)
                    dig_dict["id"]="Io_{}_{}".format(card_no,idx)
                    dig_dict ["ind_num"]= card__details.get("ind_num_{}".format(idx),"")
                    dig_dict["acq_blocked"]= card__details.get("acq_blocked_{}".format(idx),"")
                    dig_dict["mid_pos_supp"]= card__details.get("mid_pos_supp_{}".format(idx),"")
                    dig_dict["ev_rep01"]=card__details.get("ev_rep01_{}".format(idx),"")
                    dig_dict["ev_rep10"]= card__details.get("ev_rep10_{}".format(idx),"")
                    dig_dict["bounce_filt_time"]= card__details.get("bounce_filt_time_{}".format(idx),"")
                
                    dig_dict[ "map104_config_details"]["enable104mapping"]="True" if card__details.get("map_proto_{}".format(idx),"")=="1" else "False"
                    map104_details= [
                           {
                            "group_mask": map_details.get("grp_mask_{}_{}".format(card_no, idx), ""),
                            "class_mask": map_details.get("class_mask_{}_{}".format(card_no, idx), ""),
                            "ioa": map_details.get("ioa_{}_{}".format(card_no, idx), ""),
                            "data_type": map_details.get("data_type_{}_{}".format(card_no, idx), "")
                        }
                        ]
                    dig_dict[ "map104_config_details"]["map104_details"]=  map104_details
                
                    
                elif card__details["card_type"] == "DO" or card__details["card_type"] == "1":

                    config_card_type= "DO"
                    dict_name="dig_output"
                    # print("=====================1======================",card_type,config_card_type)
                    # if card_type!=config_card_type:
                    #     print("=========================2==================",card_type,config_card_type)
                    #     final_dict={"CARD{}".format(card_no):{"card_id":card_no,"num_pts":"0","card_type":config_card_type,dict_name:[]}}
                    #     return Response(json.dumps(final_dict), mimetype='application/json')
                
                    final_dict["card_type"] = "DO"
                    dig_dict["unique_key"]="{}_{}".format(card_no,idx)
                    dig_dict["id"]="Io_{}_{}".format(card_no,idx)
                    dig_dict["obj_num"] = card__details.get("obj_num_{}".format(idx), "")
                    dig_dict["one_step"] = card__details.get("one_step_{}".format(idx), "")
                    dig_dict["pul_len"] = card__details.get("pul_len_{}".format(idx), "")
                    dig_dict["sel_exec_int"] = card__details.get("sel_exec_int_{}".format(idx), "")
            
                    dig_dict[ "map104_config_details"]["enable104mapping"]="True" if card__details["map_proto_{}".format(idx)]=="1" else "False"
                
                    map104_details= [
                            {
                               
                                "group_mask": map_details.get("grp_mask_{}_{}".format(card_no, idx), ""),
                                "class_mask": map_details.get("class_mask_{}_{}".format(card_no, idx), ""),
                                "ioa": map_details.get("ioa_{}_{}".format(card_no, idx), ""),
                                "cmd_type": map_details.get("data_type_{}_{}".format(card_no, idx), "")

                            }
                        ]
                    dig_dict[ "map104_config_details"]["map104_details"]=  map104_details
                
                elif card__details["card_type"] == "AI" or card__details["card_type"] == "2":
                    config_card_type= "AI"
                    dict_name="dig_output"
                    # print("========================1===================",card_type,config_card_type)
                    # if card_type!=config_card_type:
                    #     print("==============================2=============",card_type,config_card_type)
                    #     final_dict={"CARD{}".format(card_no):{"card_id":card_no,"num_pts":"0","card_type":config_card_type,dict_name:[]}}
                    #     return Response(json.dumps(final_dict), mimetype='application/json')
                
                    final_dict["card_type"] = "AI"
                    dig_dict["unique_key"] = "{}_{}".format(card_no, idx)
                    dig_dict["enable"] = card__details.get("enable_{}".format(idx), "")
                    dig_dict["name_id"] = card__details.get("name_id_{}".format(idx), "")
                    dig_dict["acq_blocked"] = card__details.get("acq_blocked_{}".format(idx), "")
                    dig_dict["input_range"] = card__details.get("sig_range_{}".format(idx), "")
                    dig_dict["input_type"] = card__details.get("sig_type_{}".format(idx), "")
                    dig_dict["acq_mode"] = card__details.get("acq_mode_{}".format(idx), "")
                    dig_dict["deadband"] = card__details.get("tol_per_{}".format(idx), "")
                    dig_dict["abs_min"] = card__details.get("min_{}".format(idx), "")
                    dig_dict["abs_max"] = card__details.get("max_{}".format(idx), "")
                    dig_dict["scale_fact"] = card__details.get("scale_fact_{}".format(idx), "")
                    dig_dict["zero_range"] = 1
                            
                    dig_dict[ "map104_config_details"]["enable104mapping"]="True" if card__details.get("map_proto_{}".format(idx),"0")=="1" else "False"
                
                    map104_details= [
                            {
                                "group_mask": map_details.get("grp_mask_{}_{}".format(card_no, idx), ""),
                                "class_mask": map_details.get("class_mask_{}_{}".format(card_no, idx), ""),
                                "ioa": map_details.get("ioa_{}_{}".format(card_no, idx), ""),
                                "cmd_type": 7 # map_details["data_type_{}_{}".format(card_no,idx)] 
                            }
                        ]
                    dig_dict[ "map104_config_details"]["map104_details"]=  map104_details
                
                dig_list.append(dig_dict)
            
            
            final_dict[dict_name] = dig_list
            end=datetime.now()
            difference(start,end,fn)
            # print("**************GET_IO_card_Config()***************",final_dict)
            return Response(json.dumps({dictname:final_dict}), mimetype='application/json')
        else:
            return Response(json.dumps({"status":"not found"}), mimetype='application/json') 
 
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)
    
    
def save_IO_Card_Config():
    fn = "Post_IO_Card_Config()"
    try:
        start = datetime.now()
        main_dict = json.loads(request.data)
        # print("**************save_IO_Card_Config()***************",main_dict)
        num_cards=redis_cli.hget("IO_CARDS_CFG","num_cards")
       
        map_config={}
        for card_no in range(1, int(num_cards) + 1):
            pin_dict={}
            card_key = "CARD{}".format(card_no)
           
            card_dict = main_dict.get(card_key, {})
           
            if card_dict!={}:
         
                card_type = card_dict.get("card_type")
                num_pts = card_dict.get("num_pts")
               
                if card_type in ["DI", "DO","AI"] and num_pts in ["8", "16"]:
                     
                    if card_type == "DI" :
                        reg_list_key = "dig_input"
                        reg_list = card_dict.get(reg_list_key, [])
                       
                        for idx, pin_val in enumerate(reg_list, start=1):
                           
                           
                            cardno,pinno=pin_val["unique_key"].split("_")
                               
                            pin_dict ["enable_{}".format(pinno)]=pin_val["enable"]
                            pin_dict ["send_sms_{}".format(pinno)]=pin_val["send_sms"]
                            pin_dict  ["name_id_{}".format(pinno)]=pin_val["name_id"]
                            pin_dict [ "ind_num_{}".format(pinno)]=pin_val["ind_num"]
                            pin_dict [ "acq_blocked_{}".format(pinno)]=pin_val["acq_blocked"]
                            pin_dict [ "mid_pos_supp_{}".format(pinno)]=pin_val["mid_pos_supp"]
                            pin_dict [ "ev_rep01_{}".format(pinno)]=pin_val["ev_rep01"]
                            pin_dict[ "ev_rep10_{}".format(pinno)]=pin_val["ev_rep10"]
                            pin_dict [ "bounce_filt_time_{}".format(pinno)]=pin_val["bounce_filt_time"]
                            pin_dict  ["num_points"]=num_pts
                            pin_dict [ "card_id"]=card_dict.get("card_id")
                           
                            map_det=pin_val["map104_config_details"]
                          
                            if map_det["enable104mapping"] in ["True", "False"] and map_det.get("map104_details")!=[]:
                                mapping_dict = map_det["map104_details"][0]
                                mapping_dict["data_type"] = "1" if mapping_dict.get("data_type") == "SI" else "2"
                               
                                map_Proto = "1" if map_det["enable104mapping"]== "True" else "0"
                               
                                map_config["grp_mask_{}_{}".format(cardno,pinno)]= mapping_dict.get("group_mask")
                                map_config ["ioa_{}_{}".format(card_no,pinno)]= mapping_dict.get("ioa")
                                map_config["class_mask_{}_{}".format(card_no,pinno)]= mapping_dict.get("class_mask")
                                map_config["data_type_{}_{}".format(card_no,pinno)]= mapping_dict.get("data_type")
                                map_config ["name_id_{}_{}".format(card_no,pinno)]=pin_val["name_id"]
                                pin_dict["map_proto_{}".format(pinno)]=map_Proto
                                   
                            else:
                                redis_cli.hmset(name="IO_CARD_{}_CFG".format(cardno), mapping={"map_proto_{}".format(idx):map_Proto})
                           
                           
                    elif card_type=="DO":
                        reg_list_key="dig_output"
                        reg_list = card_dict.get(reg_list_key, [])
                        for idx, pin_val in enumerate(reg_list, start=1):
                           
                            cardno,pinno=pin_val["unique_key"].split("_")
                               
                            pin_dict ["enable_{}".format(pinno)]=pin_val["enable"]
                            pin_dict ["send_sms_{}".format(pinno)]=pin_val["send_sms"]
                            pin_dict  ["name_id_{}".format(pinno)]=pin_val["name_id"]
                            pin_dict [ "obj_num_{}".format(pinno)]=pin_val["obj_num"]
                            pin_dict [ "one_step_{}".format(pinno)]=pin_val["one_step"]
                            pin_dict [ "pul_len_{}".format(pinno)]=pin_val["pul_len"]
                            pin_dict[ "sel_exec_int_{}".format(pinno)]=pin_val["sel_exec_int"]
                         
                            pin_dict  ["num_points"]=num_pts
                            pin_dict [ "card_id"]=card_dict.get("card_id")
                           
                            map_det=pin_val["map104_config_details"]
                         
                            if map_det["enable104mapping"] in ["True", "False"] and map_det.get("map104_details")!=[]:
                                mapping_dict = map_det["map104_details"][0]
                           
                                map_Proto = "1" if map_det["enable104mapping"]== "True" else "0"
                                map_config["grp_mask_{}_{}".format(cardno,pinno)]= mapping_dict.get("group_mask")
                                map_config ["ioa_{}_{}".format(card_no,pinno)]= mapping_dict.get("ioa")
                                map_config["class_mask_{}_{}".format(card_no,pinno)]= mapping_dict.get("class_mask")
                                map_config["data_type_{}_{}".format(card_no,pinno)]= mapping_dict.get("cmd_type",0)
                                map_config ["name_id_{}_{}".format(card_no,pinno)]=pin_val["name_id"]
                                pin_dict["map_proto_{}".format(pinno)]=map_Proto
                                   
                            else:
                                redis_cli.hmset(name="IO_CARD_{}_CFG".format(cardno), mapping={"map_proto_{}".format(idx):map_Proto})
                    
                    elif card_type=="AI":
                        reg_list_key = "dig_output"
                    
                        reg_list = card_dict.get(reg_list_key, [])
                        for idx, pin_val in enumerate(reg_list, start=1):

                            cardno, pinno = pin_val["unique_key"].split("_")

                            # Save AI basic parameters
                            pin_dict["enable_{}".format(pinno)] = pin_val["enable"]
                            pin_dict["name_id_{}".format(pinno)] = pin_val["name_id"]
                            pin_dict["acq_blocked_{}".format(pinno)] = pin_val["acq_blocked"]
                            pin_dict["sig_range_{}".format(pinno)] = pin_val["input_range"]
                            pin_dict["sig_type_{}".format(pinno)] = pin_val["input_type"]
                            pin_dict["acq_mode_{}".format(pinno)] = pin_val["acq_mode"]
                            pin_dict["scale_fact_{}".format(pinno)] = pin_val["scale_fact"]
                            pin_dict["tol_per_{}".format(pinno)] = pin_val["deadband"]
                            pin_dict["min_{}".format(pinno)] = pin_val["abs_min"]
                            pin_dict["max_{}".format(pinno)] = pin_val["abs_max"]
                            

                            # Save card_id and number of points (if needed)
                            pin_dict["card_id"] = card_dict.get("card_id")
                            pin_dict["num_points"] = num_pts

                            # Handle map104_config_details
                            map_det = pin_val.get("map104_config_details", {})
                            map_Proto = "1" if map_det.get("enable104mapping") == "True" else "0"
                            pin_dict["map_proto_{}".format(pinno)] = map_Proto

                            if map_det["enable104mapping"] in ["True", "False"] and map_det.get("map104_details")!=[]:
                                mapping_dict = map_det["map104_details"][0]
                           
                                map_Proto = "1" if map_det["enable104mapping"]== "True" else "0"
                                map_config["grp_mask_{}_{}".format(cardno,pinno)]= mapping_dict.get("group_mask")
                                map_config ["ioa_{}_{}".format(card_no,pinno)]= mapping_dict.get("ioa")
                                map_config["class_mask_{}_{}".format(card_no,pinno)]= mapping_dict.get("class_mask")
                                map_config["data_type_{}_{}".format(card_no,pinno)]= mapping_dict.get("cmd_type",0)
                                map_config ["name_id_{}_{}".format(card_no,pinno)]=pin_val["name_id"]
                                pin_dict["map_proto_{}".format(pinno)]=map_Proto
                                   
                            else:
                                redis_cli.hmset(name="IO_CARD_{}_CFG".format(cardno), mapping={"map_proto_{}".format(idx):map_Proto})
            
            if pin_dict!={}:
                redis_cli.hmset(name="IO_CARD_{}_CFG".format(cardno), mapping=pin_dict)
        end = datetime.now()
        difference(start, end, fn)
     
        if map_config!={}:
       
            redis_cli.hmset(name="IEC104_IO_CARDS_MAP_CFG", mapping=map_config)
        end=datetime.now()
        difference(start,end,fn)
     
        return Response(json.dumps({"status": "success"}), mimetype='application/json')
       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

def IO_status():
    fn = "IO_status()"
    global redis_cli, ser_err
    try:
        start=datetime.now()
        cards_status = redis_cli.hgetall("IO_CARDS_STATUS")
        num_cards=redis_cli.hget("IO_CARDS_CFG","num_cards")
        status={}
        all_card=[]
        for card_no in range(1, int(num_cards)+1):
            card_status_resp= {}
        
            if cards_status["card_{}_type".format(card_no)] == "0":
                card_status_resp["card_type"]= "DI"
                card_status_resp["card_id"]= card_no
                di_card = []
                for cnt in range(1, 17):
                    dict_pin={
                        "name": cards_status.get("card_{}_pin_{}_name".format(card_no, cnt), ""),
                        "status": cards_status.get("card_{}_pin_{}_val".format(card_no, cnt), "")
                    }
                    di_card.append(dict_pin)
                card_status_resp["io_status"]=di_card
            
                    

            if cards_status["card_{}_type".format(card_no)] == "1":
                card_status_resp["card_type"]= "DO"
                card_status_resp["card_id"]= card_no
                do_card = []
                for cnt in range(1, 9):  
                    dict_pin={
                        "name": cards_status.get("card_{}_pin_{}_name".format(card_no, cnt), ""),
                        "status": cards_status.get("card_{}_pin_{}_val".format(card_no, cnt), "")
                       
                        
                    }
                    do_card.append(dict_pin)
                card_status_resp["io_status"]=do_card

            if cards_status["card_{}_type".format(card_no)] == "2":
                card_status_resp["card_type"]= "AI"
                card_status_resp["card_id"]= card_no
                ai_card = []
                for cnt in range(1, 9):  
                    dict_pin={
                       
                        "name": cards_status.get("card_{}_pin_{}_name".format(card_no, cnt), ""),
                        "status": cards_status.get("card_{}_pin_{}_val".format(card_no, cnt), "")

                        
                    }
                    ai_card.append(dict_pin)
                card_status_resp["io_status"]=ai_card
                
            all_card.append(card_status_resp)

              
       
        status["card_status"] = all_card
        status["status"] = "found"
        status["num_cards"]=num_cards
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps(status), mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)
    
def get_default_modbus(port)  :  
    fn="modbus_device_new"
   
    dev_details=redis_cli.hgetall("SERIAL_PORT_MODBUS_NEW_CFG")
    if dev_details==None:
          return {"status":"No Records Found !"}
    
    if dev_details["device_type"]!="1":
          return {"status":"No Records Found !"}
    
    final_list=[]
    for dev_no in range(1,int(dev_details["num_dev"])+1):
        dict_dev={
            "dev_id":dev_details["dev_id_{}".format(dev_no)],
            "enable_device":dev_details["enable_device_{}".format(dev_no)],
            "dev_name" :dev_details["dev_name_{}".format(dev_no)],
            "loc_name":dev_details["loc_name_{}".format(dev_no)],
            "slave_id":dev_details["slave_id_{}".format(dev_no)],
            "retries":dev_details["retries_{}".format(dev_no)],
            "poll_faulty_cnt":dev_details["poll_faulty_cnt_{}".format(dev_no)],
            "resp_timeout":dev_details["resp_timeout_{}".format(dev_no)],
            "num_points":dev_details["num_points_{}".format(dev_no)],
            "num_points":dev_details["num_points_{}".format(dev_no)]
                
            }
        final_list.append(dict_dev)
        
    dict_final={
        
        "num_dev":dev_details["num_dev"],
        "port":port,
        "dev_det":final_list
    }   

    if final_list!=[]:
        dict_final["status"]="found"
    
        return dict_final
    else:   
        return {"status":"No Records Found !"}
def get_default_modbus_register(input):
        # input = json.loads(request.data)
        if redis_cli.exists("SERIAL_PORT_MODBUS_MET_{}_NEW_CFG".format(input["dev_id"])):
            reg_details=redis_cli.hgetall("SERIAL_PORT_MODBUS_MET_{}_NEW_CFG".format(input["dev_id"]))
        else:
            return {"status":"No Records Found !"}
    
        num_points=redis_cli.hget("SERIAL_PORT_MODBUS_NEW_CFG".format(input["port"]),"num_points_{}".format(input["dev_id"]))
        # map_details=redis_cli.hgetall("IEC104_MODBUS_MAP_CFG")
        final_list=[]
        for reg_no in range(1,int(num_points)+1):
            dict_reg={
               
                "unique_key":"{}_{}".format(input["dev_id"],reg_no),
                "reg_id":reg_no,
                "name_id":reg_details["name_id_{}".format(reg_no)],
                "func_type":reg_details["func_type_{}".format(reg_no)],
                "start_addr":reg_details["start_addr_{}".format(reg_no)],
                "num_regs":reg_details["num_regs_{}".format(reg_no)],
                "format":reg_details["format_{}".format(reg_no)],
                "rep_mode":reg_details["rep_mode_{}".format(reg_no)],
                "tol_per":reg_details["tol_per_{}".format(reg_no)],
                "tol_min":reg_details["tol_min_{}".format(reg_no)],
                "tol_max":reg_details["tol_max_{}".format(reg_no)],
                "scale_fact":reg_details["scale_fact_{}".format(reg_no)],
                # "zero_val":reg_details["zero_val_{}".format(reg_no)],
                # "send_sms":reg_details["send_sms_{}".format(reg_no)],
                # "map_proto":reg_details["map_proto_{}".format(reg_no)]
                "map_config":{}
            }
           
            if reg_details["map_proto_{}".format(reg_no)]=="0":
                dict_reg["map_config"]=None
            elif  reg_details["map_proto_{}".format(reg_no)]=="1":
                dict_reg["map_config"]["map104config"]="True"
         
                # map_dict = [{
                #     "group_mask": map_details.get("grp_mask_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,), "null"),
                #     "class_mask": map_details.get("class_mask_{}_{}_{}".format(input["port"],input["dev_id"],reg_no), "null"),
                #     "data_type": map_details.get("data_type_{}_{}_{}".format(input["port"],input["dev_id"],reg_no), "null"),
                #     "ioa": map_details.get("ioa_{}_{}_{}".format(input["port"],input["dev_id"],reg_no), "null"),
                #             }]
                # dict_reg["map_config"]["map104_details"]=map_dict
           
            final_list.append(dict_reg)
     
        return  final_list
           
def modbus_device():
    fn="modbus_device_new"
    try:
        start = datetime.now()
        args = request.args
       
        if args != {} and "port" in args:
            if args['port'] != "":
                port = args.get('port')
            else:
                return "Error port number is not given!"
            
            
        dev_details=redis_cli.hgetall("SERIAL_PORT_{}_CFG".format(port))
        if dev_details==None:
           default_cfg=get_default_modbus(port)
           return Response(json.dumps(default_cfg), mimetype='application/json')
        
        if dev_details["device_type"]!="1":
            default_cfg=get_default_modbus(port)
            return Response(json.dumps(default_cfg), mimetype='application/json')
    
    
        final_list=[]
        for dev_no in range(1,int(dev_details["num_dev"])+1):
            dict_dev={
                    "dev_id": dev_details.get("dev_id_{}".format(dev_no), ""),
                    "enable_device": dev_details.get("enable_device_{}".format(dev_no), ""),
                    "dev_name": dev_details.get("dev_name_{}".format(dev_no), ""),
                    "loc_name": dev_details.get("loc_name_{}".format(dev_no), ""),
                    "slave_id": dev_details.get("slave_id_{}".format(dev_no), ""),
                    "retries": dev_details.get("retries_{}".format(dev_no), ""),
                    "poll_faulty_cnt": dev_details.get("poll_faulty_cnt_{}".format(dev_no), ""),
                    "resp_timeout": dev_details.get("resp_timeout_{}".format(dev_no), ""),
                    "num_points": dev_details.get("num_points_{}".format(dev_no), "")
                 
             }
            final_list.append(dict_dev)
         
        dict_final={
           
            "num_dev":dev_details["num_dev"],
            "port":port,
            "dev_det":final_list
        }  

        end=datetime.now()
        difference(start,end,fn) 

        if final_list!=[]:
            dict_final["status"]="found"
            return dict_final 
          
        #     get_modbus_default["port"]=port
        #     return Response(json.dumps(get_modbus_default), mimetype='application/json')
    
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400) 
    
def modbus_register():
    fn="modbus_register"
    try:

        start=datetime.now()
        print(start)
        input = json.loads(request.data)
        device_type=redis_cli.hget("SERIAL_PORT_{}_CFG".format(input["port"]),"device_type")
        if device_type!="1":
            default_cfg=get_default_modbus_register(input)
            return Response(json.dumps({"status":"found", "dev_id":input["dev_id"], "reg_details": default_cfg}), mimetype='application/json')
        if redis_cli.exists("PORT_{}_MODBUS_DEV_{}_CFG".format(input["port"],input["dev_id"])):
            reg_details=redis_cli.hgetall("PORT_{}_MODBUS_DEV_{}_CFG".format(input["port"],input["dev_id"]))
        else:
            default_cfg=get_default_modbus_register(input)
            return Response(json.dumps({"status":"found", "dev_id":input["dev_id"], "reg_details": default_cfg}), mimetype='application/json')
        num_points=redis_cli.hget("SERIAL_PORT_{}_CFG".format(input["port"]),"num_points_{}".format(input["dev_id"]))
        final_list=[]
        for reg_no in range(1,int(num_points)+1):
            dict_reg={
               
                "unique_key": "{}_{}".format(input.get("dev_id", ""), reg_no),
                "reg_id": reg_no,
                "name_id": reg_details.get("name_id_{}".format(reg_no)),
                "func_type": reg_details.get("func_type_{}".format(reg_no)),
                "start_addr": reg_details.get("start_addr_{}".format(reg_no)),
                "num_regs": reg_details.get("num_regs_{}".format(reg_no)),
                "format": reg_details.get("format_{}".format(reg_no)),
                "rep_mode": reg_details.get("rep_mode_{}".format(reg_no)),
                "tol_per": reg_details.get("tol_per_{}".format(reg_no)),
                "tol_min": reg_details.get("tol_min_{}".format(reg_no)),
                "tol_max": reg_details.get("tol_max_{}".format(reg_no)),
                "scale_fact": reg_details.get("scale_fact_{}".format(reg_no)),
                # "zero_val":reg_details["zero_val_{}".format(reg_no)],
                # "send_sms":reg_details["send_sms_{}".format(reg_no)],
                # "map_proto":reg_details["map_proto_{}".format(reg_no)]
                "map_config":{}
            }
           
            if reg_details.get("map_proto_{}".format(reg_no),"0")=="0":
                dict_reg["map_config"]["map104config"]="False"
                dict_reg["map_config"]["map104_details"]=[]
            if  reg_details.get("map_proto_{}".format(reg_no),"0")=="1":
                dict_reg["map_config"]["map104config"]="True"
                dict_reg["map_config"]["map104_details"]=[]
         
                # map_dict = [{
                #     "group_mask": map_details.get("grp_mask_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,), "null"),
                #     "class_mask": map_details.get("class_mask_{}_{}_{}".format(input["port"],input["dev_id"],reg_no), "null"),
                #     "data_type": map_details.get("data_type_{}_{}_{}".format(input["port"],input["dev_id"],reg_no), "null"),
                #     "ioa": map_details.get("ioa_{}_{}_{}".format(input["port"],input["dev_id"],reg_no), "null"),
                #             }]
                # dict_reg["map_config"]["map104_details"]=map_dict
           
            final_list.append(dict_reg)
        end=datetime.now()
        print(end)
        difference(start,end,fn)
        print(final_list)
        return Response(json.dumps({"status":"found", "dev_id":input["dev_id"], "reg_details": final_list}), mimetype='application/json')
           
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)   
    
    
def modbus_104_details():
    fn="modbus_104_details"
    try:    
        start=datetime.now()
        input=json.loads(request.data)
        print("========modbus 104============>>>>",input)
        device_type=redis_cli.hget("SERIAL_PORT_{}_CFG".format(input["port"]),"device_type")
        if device_type!="1":
                final_result={
                    "status" :"found",
                    "port_id" : input["port"],
                    "dev_id":input["dev_id"],
                    "reg_id":input["reg_no"],
                    "map_config":None
                    }
                return Response(json.dumps(final_result), mimetype='application/json')
        else:

            final_result={
                        "status" :"found",
                        "port_id" : input["port"],
                        "dev_id":input["dev_id"],
                        "reg_id":input["reg_no"],
                        "map_config":{}
                        }
            group_mask=redis_cli.hget("IEC104_MODBUS_MAP_CFG","grp_mask_{}_{}_{}".format(input["port"],input["dev_id"],input["reg_no"]))
            class_mask=redis_cli.hget("IEC104_MODBUS_MAP_CFG","class_mask_{}_{}_{}".format(input["port"],input["dev_id"],input["reg_no"]))
            data_type=redis_cli.hget("IEC104_MODBUS_MAP_CFG","data_type_{}_{}_{}".format(input["port"],input["dev_id"],input["reg_no"]))
            ioa=redis_cli.hget("IEC104_MODBUS_MAP_CFG","ioa_{}_{}_{}".format(input["port"],input["dev_id"],input["reg_no"]))
            
            map_dict = [{
                    "group_mask":group_mask,
                    "class_mask":class_mask,
                    "data_type": data_type,
                    "ioa": ioa,
                            }]
            
            
            final_result["map_config"]["map104config"]="True"
            final_result["map_config"]["map104_details"]=map_dict

            end=datetime.now()
            difference(start,end,fn)
            return Response(json.dumps(final_result), mimetype='application/json')
 
    except Exception as e:
            logerr("---------------------------------") 
            exc_type, exc_obj, exc_tb = sys.exc_info()
            logerr(' %s Error on line number : %s : %s' %
                (fn, exc_tb.tb_lineno, e))
            logerr("---------------------------------")
            return Response(ser_err, mimetype='application/json', status=400)   
    
def save_Modbus_Device_Config():
    fn = "Post_Modbus_Device_Config()"
    global redis_cli, ser_err, post_resp, CONF_VALIDATION
    try:
        start=datetime.now()
        input=json.loads(request.data)


        print("====================save modbus==================>>>>>>>>>>>>",input )
        
        if input["num_dev"]=="0" and  input["dev_det"]:
          return Response(json.dumps({"status": "invalid input !"}), mimetype='application/json')
     
        dev_det=input.pop("dev_det")
        input["device_type"]="1"
       
     
        if input["num_dev"]=="0" or dev_det==[]:
            redis_cli.hmset(name="SERIAL_PORT_{}_CFG".format(input["port"]), mapping= {"num_dev":input["num_dev"]})
            return Response(json.dumps({"status":"success"}), mimetype='application/json')
        
        dev_dict={}
        map_dict={}
       
        for dev_id in range(1,int(input["num_dev"])+1):
            device=dev_det[dev_id-1]
     
            if "reg_details" in device.keys():
                register=dev_det[dev_id-1]["reg_details"]         
            else:
                register=[]
            dev_dict["enable_device_{}".format(dev_id)]=device["enable_device"]
            dev_dict["dev_name_{}".format(dev_id)]=device["dev_name"]
            dev_dict["loc_name_{}".format(dev_id)]=device["loc_name"]
            dev_dict["slave_id_{}".format(dev_id)]=device["slave_id"]
            dev_dict["retries_{}".format(dev_id)]=device["retries"]
            dev_dict["poll_faulty_cnt_{}".format(dev_id)]=device["poll_faulty_cnt"]
            dev_dict["resp_timeout_{}".format(dev_id)]=device["resp_timeout"]
            dev_dict["num_dev"]=input["num_dev"]
            dev_dict["num_points_{}".format(dev_id)]=device["num_points"]
            reg_dict={}
            if device["enable_device"]!=0:
                if register !=[] and device["num_points"]!="0":
                    for reg_id in range (1, int(device["num_points"])+1) :  
                        reg_dict["name_id_{}".format(reg_id)] =register[reg_id-1]["name_id"]
                        reg_dict["func_type_{}".format(reg_id)] =register[reg_id-1]["func_type"]
                        reg_dict["start_addr_{}".format(reg_id)] =register[reg_id-1]["start_addr"]
                        reg_dict["num_regs_{}".format(reg_id)]=register[reg_id-1][ "num_regs"]
                        reg_dict["format_{}".format(reg_id)] =register[reg_id-1]["format"]
                        reg_dict["rep_mode_{}".format(reg_id)]= register[reg_id-1]["rep_mode"]
                        reg_dict["tol_per_{}".format(reg_id)]=register[reg_id-1]["tol_per"]
                        reg_dict["scale_fact_{}".format(reg_id)]=register[reg_id-1]["scale_fact"]
                        reg_dict["tol_min_{}".format(reg_id)]=register[reg_id-1]["tol_min"]
                        reg_dict["tol_max_{}".format(reg_id)]=register[reg_id-1]["tol_max"]
            
                        mapping=register[reg_id-1]["map_config"]
                    
                        
                        if mapping["map104config"]=="True":
                            if mapping["map104_details"]!=[]:
                                print("====true 1==>",register[reg_id-1]["name_id"])
                                reg_dict["map_proto_{}".format(reg_id)]="1"
                                map_dict["grp_mask_{}_{}_{}".format(input["port"],dev_id,reg_id)]=mapping["map104_details"][0]["group_mask"]
                                map_dict ["class_mask_{}_{}_{}".format(input["port"],dev_id,reg_id)]=mapping["map104_details"][0]["class_mask"]
                                map_dict[ "data_type_{}_{}_{}".format(input["port"],dev_id,reg_id)]=mapping["map104_details"][0]["data_type"]
                                map_dict[ "ioa_{}_{}_{}".format(input["port"],dev_id,reg_id)]=mapping["map104_details"][0]["ioa"]
                                map_dict["dev_name_{}_{}".format(input["port"],dev_id)]=device["dev_name"]
                                map_dict["name_id_{}_{}_{}".format(input["port"],dev_id,reg_id)] =register[reg_id-1]["name_id"]
                                map_dict["enable_device_{}_{}".format(input["port"],dev_id)] =device["enable_device"]
                                map_dict["map_proto_{}_{}_{}".format(input["port"],dev_id,reg_id)]="1"
                            else:
                                print("====true 2==>",register[reg_id-1]["name_id"],dev_id,reg_id)
                                map_dict["map_proto_{}_{}_{}".format(input["port"],dev_id,reg_id)]="1"
                                reg_dict["map_proto_{}".format(reg_id)]="1"
                        else:
                            print("====false 1==>",register[reg_id-1]["name_id"],dev_id,reg_id)
                            reg_dict["map_proto_{}".format(reg_id)]="0"  
                            map_dict["map_proto_{}_{}_{}".format(input["port"],dev_id,reg_id)]="0"
                        # else:
                        #     print("====false 2==>",register[reg_id-1]["name_id"],dev_id,reg_id)
                        #     reg_dict["map_proto_{}".format(reg_id)]="0" 
                        #     map_dict["map_proto_{}_{}_{}".format(input["port"],dev_id,reg_id)]="0"
                            
                    if reg_dict!={}:
                
                        redis_cli.delete("PORT_{}_MODBUS_DEV_{}_CFG".format(input["port"],dev_id))
                        redis_cli.hmset(name="PORT_{}_MODBUS_DEV_{}_CFG".format(input["port"],dev_id), mapping= reg_dict)    
                else:
                    if redis_cli.exists("PORT_{}_MODBUS_DEV_{}_CFG".format(input["port"],dev_id)):
                        pass
                    else:
                        temp=redis_cli.hgetall("SERIAL_PORT_MODBUS_MET_{}_NEW_CFG".format(dev_id))
                        # print("=======temp=========",temp)
                        redis_cli.hmset(name="PORT_{}_MODBUS_DEV_{}_CFG".format(input["port"],dev_id), mapping= temp)   
            if dev_dict!={}:
                # print("========dev_dict=======print====",)
                redis_cli.hmset(name="SERIAL_PORT_{}_CFG".format(input["port"]), mapping= dev_dict)
        
            if map_dict!={}:
                redis_cli.hmset(name="IEC104_MODBUS_MAP_CFG".format(input["port"],dev_id), mapping= map_dict)
    
        return Response(json.dumps({"status":"success"}), mimetype='application/json')
 
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)
 
def get_default_iec103(port):
        

        y_n={"1":"Yes","0":"No"}   
        dev_details=redis_cli.hgetall("SERIAL_PORT_103NEW_CFG")
        final_list=[]
        for dev_no in range(1,int(dev_details["num_dev"])+1):
            dict_dev={
                "loc_name": dev_details["loc_name_{}".format(dev_no)],
                    "enable_device": dev_details["enable_device_{}".format(dev_no)],
                    "dev_name": dev_details["dev_name_{}".format(dev_no)],
                    "resp_timeout":dev_details["resp_timeout_{}".format(dev_no)],
                    "retries": dev_details["retries_{}".format(dev_no)],
                    "num_points": dev_details["num_points_{}".format(dev_no)],
                    "link_add": dev_details["link_addr_{}".format(dev_no)],
                    "asdu_add": dev_details["asdu_addr_{}".format(dev_no)],
                    "dev_id":dev_no
                 
             }
            final_list.append(dict_dev)
            
        
            
        port_det={
           
         
            "num_dev":dev_details["num_dev"],
            "port":port,
            
            "asdu_add_size": get_iec103_default["asdu_add_size"],
            "time_sync_inter": get_iec103_default["time_sync_inter"],
            "gi_interval": get_iec103_default["gi_interval"],
            "common_asdu_add": get_iec103_default["common_asdu_add"],
            "time_sync_enable": get_iec103_default["time_sync_enable"],
            "gi_enable": get_iec103_default["gi_enable"],
            
            "link_address":get_iec103_default["link_address"],
            "class_1_poll":get_iec103_default["class_1_poll"],
            "class_2_poll":get_iec103_default["class_2_poll"],
            "reconnect_period":get_iec103_default["reconnect_period"],
            
            "dev_det":final_list
        }   
        
        if port_det!={}:
            port_det["status"]="found"
        else:
            get_iec103_default["port"]=port
            port_det=get_iec103_default
            
        
        return port_det
def get_default_103_register(input):
        # input = json.loads(request.data)
      
        if redis_cli.exists("SERIAL_PORT_103_DEV_{}_NEW_CFG".format(input["dev_id"])):
            reg_details=redis_cli.hgetall("SERIAL_PORT_103_DEV_{}_NEW_CFG".format(input["dev_id"]))
        else:
            return Response(json.dumps({"status":"No Records Found"}), mimetype='application/json')
        
        num_points=redis_cli.hget("SERIAL_PORT_{}_CFG".format(input["port"]),"num_points_{}".format(input["dev_id"]))
       
        # map_details=redis_cli.hgetall("IEC104_IEC103_MAP_CFG")
        final_list=[]
        for reg_no in range(1,int(num_points)+1):
            dict_reg={
                
                "unique_key":"{}_{}".format(input["dev_id"],reg_no),
                "reg_id":reg_no,
                "asdu_name": reg_details["asdu_name_{}".format(reg_no)],
                "asdu_type": reg_details["asdu_type_{}".format(reg_no)],
                "funtion_type": reg_details["fn_type_{}".format(reg_no)],
                "info_num": reg_details["info_num_{}".format(reg_no)],
                "no_of_points": reg_details["num_objs_{}".format(reg_no)],
                "map_config": {}
               
            }
            # map_list=[]
            # if  reg_details["map_proto_{}".format(reg_no)]=="1":
             
            #     for map_no in range(1,int(dict_reg["no_of_points"])+1):
            #         map_dict = {
            #         "unique_key":"{}_{}_{}".format(input["dev_id"],reg_no,map_no),
            #         "group_mask": map_details.get("grp_mask_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null"),
            #         "class_mask": map_details.get("class_mask_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null"),
            #         "data_type": map_details.get("data_type_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null"),
            #         "ioa": map_details.get("ioa_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null"),
            #         "enable": map_details.get("map_enable_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null")
            #                 }
            #         map_list.append(map_dict)
                   
            #     dict_reg["map_config"]["map104_details"]=map_list
            #     dict_reg["map_config"]["map104config"]="True"
               
            # else:
               
            dict_reg["map_config"]=None
               
            final_list.append(dict_reg)
        # print("===============",final_list)
        return  final_list
   
def IEC103_device():
    fn="IEC103_device_new"
    try:
        start=datetime.now()
        args = request.args
      
        if args != {} and "port" in args:
            if args['port'] != "":
                port = args.get('port')
              
            else:
                return "Error port number is not given!"
        
        y_n={"1":"Yes","0":"No"}   
        dev_details=redis_cli.hgetall("SERIAL_PORT_{}_CFG".format(port))
        
     
        if dev_details==None or dev_details=={}:
            default_cfg=get_default_iec103(port)
            default_cfg["port"]=port
            return Response(json.dumps(default_cfg), mimetype='application/json')
       
       
        if dev_details["device_type"]!="2":
            default_cfg=get_default_iec103(port)
            # print(default_cfg)
            default_cfg["port"]=port
            return Response(json.dumps(default_cfg), mimetype='application/json')
            
        
        final_list=[]
        for dev_no in range(1,int(dev_details["num_dev"])+1):
            dict_dev={
                
                    "loc_name": dev_details.get("loc_name_{}".format(dev_no), ""),
                    "enable_device": dev_details.get("enable_device_{}".format(dev_no), ""),
                    "dev_name": dev_details.get("dev_name_{}".format(dev_no), ""),
                    "resp_timeout": dev_details.get("resp_timeout_{}".format(dev_no), ""),
                    "retries": dev_details.get("retries_{}".format(dev_no), ""),
                    "num_points": dev_details.get("num_points_{}".format(dev_no), ""),
                    "link_add": dev_details.get("link_addr_{}".format(dev_no), ""),
                    "asdu_add": dev_details.get("asdu_addr_{}".format(dev_no), ""),
                    "dev_id": dev_no
                 
             }
            final_list.append(dict_dev)
            
        
            
        port_det={
           
            "num_dev": dev_details.get("num_dev", ""),
            "port": port,
            
            "asdu_add_size": dev_details.get("asdu_add_size", ""),
            "time_sync_inter": dev_details.get("ts_int", ""),
            "gi_interval": dev_details.get("gi_int", ""),
            "common_asdu_add": dev_details.get("comn_asdu", ""),
            "time_sync_enable": y_n.get(dev_details.get("send_ts_init", ""), ""),
            "gi_enable": y_n.get(dev_details.get("send_gi_init", ""), ""),
            
            "link_address": dev_details.get("link_add_size", ""),
            "class_1_poll": dev_details.get("class1_poll_cycle_time", ""),
            "class_2_poll": dev_details.get("class2_poll_cycle_time", ""),
            "reconnect_period": dev_details.get("reconnect_period", ""),
            
            "dev_det": final_list
        }   
        
        if port_det!={}:
            port_det["status"]="found"
        else:
            default_cfg=get_default_iec103(port)
            default_cfg["port"]=port
            port_det=default_cfg
          
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps(port_det), mimetype='application/json')
    
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)   
def IEC_103_register():
    fn="IEC_103_register"
    try :
      
        start=datetime.now()
        input = json.loads(request.data)
        # print("======>>>>>>",input)

        device_type=redis_cli.hget("SERIAL_PORT_{}_CFG".format(input["port"]),"device_type")
        if device_type!="2":
                    default_cfg=get_default_103_register(input)
                    # print(default_cfg)
                    # default_cfg["port"]=input["port"]
                    return Response(json.dumps({"status":"found", "dev_id":input["dev_id"], "reg_details": default_cfg}), mimetype='application/json')
   
        if redis_cli.exists("PORT_{}_IEC103_DEV_{}_CFG".format(input["port"],input["dev_id"])):
            reg_details=redis_cli.hgetall("PORT_{}_IEC103_DEV_{}_CFG".format(input["port"],input["dev_id"]))
        else:
            default_cfg=get_default_103_register(input)
            return Response(json.dumps({"status":"found", "dev_id":input["dev_id"], "reg_details": default_cfg}), mimetype='application/json')
        
        num_points=redis_cli.hget("SERIAL_PORT_{}_CFG".format(input["port"]),"num_points_{}".format(input["dev_id"]))
       
        # map_details=redis_cli.hgetall("IEC104_IEC103_MAP_CFG")
        # end =datetime.now()
        # difference(start,end,fn)
        # print("===================================database operation ended======================")

        # start=datetime.now()
        final_list=[]
        for reg_no in range(1,int(num_points)+1):
            dict_reg={
                
                "unique_key":"{}_{}".format(input["dev_id"],reg_no),
                "reg_id":reg_no,
                "asdu_name": reg_details.get("asdu_name_{}".format(reg_no), ""),
                "asdu_type": reg_details.get("asdu_type_{}".format(reg_no), ""),
                "funtion_type": reg_details.get("fn_type_{}".format(reg_no), ""),
                "info_num": reg_details.get("info_num_{}".format(reg_no), ""),
                "no_of_points": reg_details.get("num_objs_{}".format(reg_no), ""),
                "map_config": {}
               
            }
         
            if  reg_details["map_proto_{}".format(reg_no)]=="1":
                dict_reg["map_config"]["map104_details"]=[]
                dict_reg["map_config"]["map104config"]="True"
            else:
                dict_reg["map_config"]["map104_details"]=[]
                dict_reg["map_config"]["map104config"]="False"
             
            #     for map_no in range(1,int(dict_reg["no_of_points"])+1):
            #         map_dict = {
            #         "unique_key":"{}_{}_{}".format(input["dev_id"],reg_no,map_no),
            #         "group_mask": map_details.get("grp_mask_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null"),
            #         "class_mask": map_details.get("class_mask_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null"),
            #         "data_type": map_details.get("data_type_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null"),
            #         "ioa": map_details.get("ioa_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null"),
            #         "enable": map_details.get("map_enable_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no), "null")
            #                 }
            #         map_list.append(map_dict)
                   
            #     dict_reg["map_config"]["map104_details"]=map_list
            #     dict_reg["map_config"]["map104config"]="True"
               
            # else:
               
            #     dict_reg["map_config"]=None
               
            final_list.append(dict_reg)
        end =datetime.now()
        difference(start,end,fn)
        return Response(json.dumps({"status":"found", "dev_id":input["dev_id"], "reg_details": final_list}), mimetype='application/json')
   
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)       
    
def IEC_103_MAP104_details():
    fn="IEC_103_register"
    try :
            start=datetime.now()
            input=json.loads(request.data)
            
            final_list=[]
            dict_reg={"map_config":{"map104_details":""}}
            map_list=[]
            reg_no=input["reg_no"]
            num_obj=redis_cli.hget("PORT_{}_IEC103_DEV_{}_CFG".format(input["port"],input["dev_id"]),"num_objs_{}".format(reg_no))
            is_104_enable=redis_cli.hget("IEC104_IEC103_MAP_CFG","map_proto_{}_{}_{}".format(input["port"],input["dev_id"],reg_no))
            if is_104_enable=="1":
                for map_no in range(1,int(num_obj)+1):
                    class_mask=redis_cli.hget("IEC104_IEC103_MAP_CFG","class_mask_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no))
                    group_mask=redis_cli.hget("IEC104_IEC103_MAP_CFG","grp_mask_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no))
                    data_type=redis_cli.hget("IEC104_IEC103_MAP_CFG","data_type_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no))
                    ioa=redis_cli.hget("IEC104_IEC103_MAP_CFG","ioa_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no))
                    map_enable_=redis_cli.hget("IEC104_IEC103_MAP_CFG","map_enable_{}_{}_{}_{}".format(input["port"],input["dev_id"],reg_no,map_no))
                    map_dict = {
                    "unique_key":"{}_{}_{}".format(input["dev_id"],reg_no,map_no),
                    "class_mask": class_mask,
                    "group_mask": group_mask,
                    "data_type": data_type,
                    "ioa": ioa,
                    "enable": map_enable_
                            }
                    map_list.append(map_dict)
                    
                dict_reg["map_config"]["map104_details"]=map_list
                dict_reg["map_config"]["map104config"]="True"
            else:
                dict_reg["map_config"]["map104_details"]=[]
                dict_reg["map_config"]["map104config"]="False"
            
            final_list.append(dict_reg)
            end=datetime.now()
            difference(start,end,fn)
            return Response(json.dumps({"status":"found", "dev_id":input["dev_id"], "port_id":input["port"],"reg_id":reg_no,"reg_details": final_list}), mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)       
    

    
def save_iec103_Device_Config():  
    fn="save_iec103"
 
    try:
        start=datetime.now()
        input= json.loads(request.data)
        print("====================save iec103==================>>>>>>>>>>>>",input )
        port= input["port"]
        if input["time_sync_enable"] =="Yes":
            input["time_sync_enable"]=1
        else:
              input["time_sync_enable"]=0
             
        if input["gi_enable"]=="Yes":      
             input["gi_enable"]=1
        else:
            input["gi_enable"]=0
           
           
        app_link={
                "asdu_add_size": input["asdu_add_size"],
                "ts_int": input["time_sync_inter"],
                "gi_int": input["gi_interval"],
                "comn_asdu": input["common_asdu_add"],
                "send_ts_init": input["time_sync_enable"],
                "send_gi_init": input["gi_enable"],
                "link_add_size": input["link_address"],
                "class1_poll_cycle_time": input["class_1_poll"],
                "class2_poll_cycle_time": input["class_2_poll"],
                "reconnect_period": input["reconnect_period"],
                "num_dev":input["num_dev"]
                }
               
       
        redis_cli.hmset(name="SERIAL_PORT_{}_CFG".format(port), mapping= app_link)
           
        if input["dev_det"]!=[]:
 
            return_= Post_IEC103Dev_Config(port, int(input["num_dev"]), input.pop("dev_det"))
        else:
            del input['dev_det']
            redis_cli.hmset(name="SERIAL_PORT_{}_CFG".format(port), mapping= {"num_dev":"0"})
            return_="success"
 
       
 
        resp_dict= {}
        if return_ == "success":
            resp_dict["status"]= "success"
        else:
            resp_dict["status"]= return_
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps(resp_dict), mimetype='application/json')
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
    
def Post_IEC103Dev_Config(port, num_devs, dev_details):
    fn= "Post_IEC103Dev_Config()"
    global redis_cli, ser_err
    try:
     
        if dev_details!=None:
            dev_dict={}
            map_dict={}
   
            for dev_id in range(1,int(num_devs)+1):
                
                dev_det_dict=dev_details[dev_id-1]
                # if dev_det_dict["enable_device"]=="1":
                
                dev_dict["loc_name_{}".format(dev_id)]= dev_det_dict["loc_name"]
                dev_dict["enable_device_{}".format(dev_id)]= dev_det_dict["enable_device"]
                dev_dict["resp_timeout_{}".format(dev_id)]= dev_det_dict["resp_timeout"]
                dev_dict["retries_{}".format(dev_id)]= dev_det_dict["retries"]
                dev_dict["num_asdu_{}".format(dev_id)] =dev_det_dict["num_points"]
                dev_dict["link_addr_{}".format(dev_id)]= dev_det_dict["link_add"]
                dev_dict["asdu_addr_{}".format(dev_id)]= dev_det_dict["asdu_add"]
                dev_dict["dev_name_{}".format(dev_id)]=dev_det_dict["dev_name"]
                dev_dict["num_points_{}".format(dev_id)]=dev_det_dict["num_points"]
                    
                
                
                if "reg_details" in dev_det_dict :
                    reg_list= dev_det_dict.pop("reg_details")
            
                    if reg_list!=[]:
                        asdu_cfg={}
                        for reg_id in range(1,int(dev_det_dict["num_points"])+1):
                    
                            asdu=reg_list[reg_id-1]

                            print(asdu)

                            asdu_cfg["asdu_name_{}".format(reg_id)]= asdu["asdu_name"]
                            asdu_cfg["asdu_type_{}".format(reg_id)]= asdu["asdu_type"]
                            asdu_cfg["fn_type_{}".format(reg_id)]= asdu["funtion_type"]
                            asdu_cfg["info_num_{}".format(reg_id)]= asdu["info_num"]
                            asdu_cfg["num_objs_{}".format(reg_id)]= asdu["no_of_points"]
                        
                            # if asdu["map_config"]!="None" :
                        
                            if asdu["map_config"]["map104config"]=="True":
                                map_details=asdu["map_config"]["map104_details"]
                                asdu_cfg["map_proto_{}".format(reg_id)]= "1"
                                if map_details!=[]:
                        
                                    for map_id in range(1,int(asdu["no_of_points"])+1):
                                
                                        map_config=map_details[map_id-1]
                                        prefix_code="_{}_{}_{}_{}".format(port,dev_id,reg_id,map_id)
                                    
                                        map_dict["grp_mask{}".format(prefix_code)]=map_config["group_mask"]
                                        map_dict["class_mask{}".format(prefix_code)]=map_config["class_mask"]
                                        map_dict["data_type{}".format(prefix_code)]=map_config["data_type"]
                                        map_dict["ioa{}".format(prefix_code)]=map_config["ioa"]
                                        map_dict["map_enable{}".format(prefix_code)]=map_config["enable"]
                                        map_dict["dev_name_{}_{}".format(port,dev_id)]=dev_det_dict["dev_name"]
                                        map_dict["asdu_name{}".format(prefix_code)]= asdu["asdu_name"]
                            else:
                                asdu_cfg["map_proto_{}".format(reg_id)]= "0"
                            
                            # else:
                            #     asdu_cfg["map_proto_{}".format(reg_id)]= "0"
                            
                        
                    
                        if asdu_cfg!={}:
                            redis_cli.delete("PORT_{}_IEC103_DEV_{}_CFG".format(port,dev_id))
                            redis_cli.hmset(name="PORT_{}_IEC103_DEV_{}_CFG".format(port,dev_id), mapping= asdu_cfg)
                # else:
                    
                #     if dev_det_dict["num_points"]!="0" and "reg_details" not in dev_det_dict:
                #         temp=redis_cli.hgetall("SERIAL_PORT_103_DEV_{}_NEW_CFG".format(dev_id))

                #         redis_cli.hmset(name="PORT_{}_IEC103_DEV_{}_CFG".format(port,dev_id), mapping=temp)

            # else:
            #     redis_cli.hmset(name="SERIAL_PORT_{}_CFG".format(port), mapping=dev_dict)

            if map_dict !={}:
                redis_cli.hmset(name="IEC104_IEC103_MAP_CFG", mapping= map_dict)
    
            if dev_dict !={}:
                redis_cli.hmset(name="SERIAL_PORT_{}_CFG".format(port), mapping= dev_dict)
            return "success"
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
    
def SerialPort_Device_Status():
    fn= "SerPort_Device_Status()"
    global redis_cli, ser_err
    try:
        start=datetime.now()
        port= None
        args= request.args
        main_dict= {}
        if args != {} :
            if "port" in args:
                if args['port'] != "":
                    port= args.get('port')
                else:
                    return "Error port number is not given!"
            if "dev_id" in args:
                if args['dev_id'] != "":
                   dev_id=args.get("dev_id")
                else:
                    return "Error dev_id is not given!"
        if not port in ["1", "2"]:
            main_dict["status"]= "User given port number is invalid."
            main_dict= json.dumps(main_dict)
            return Response(main_dict, mimetype='application/json')  
        field= "SERIAL_PORT_{}_CFG".format(port)
        num_dev= redis_cli.hget(field, "num_dev")
        device_type= redis_cli.hget(field, "device_type")
        if device_type == "1":
            main_dict= Modbus_Status(port, int(num_dev),dev_id)

        elif device_type == "2":
            main_dict= IEC103_Status(port, int(num_dev),dev_id)
        else:
            resp= json.dumps({"status": "Invalid protocol is not given!"})
            return Response(resp, mimetype='application/json')
        resp11= main_dict
        end=datetime.now()
        difference(start,end,fn)
       
        return Response(json.dumps(resp11), mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
    

    
def RTU_Device_Status():
   
    fn = "RTU_Device_Status()"
    global redis_cli, ser_err
    try:
       
        start=datetime.now()
        main_dict = {}

        # local =False
        # if local==False:
        #     return Response(json.dumps({"status":"No Records Found!"}), mimetype='application/json')
        
        if redis_cli.exists("DEVICE_STATUS")==0:
            print("=========hash not exist===================")
            return Response(json.dumps({"status":"No Records Found!"}), mimetype='application/json')
     
        dev_status = redis_cli.hgetall("DEVICE_STATUS")
 
        gen_cfg = redis_cli.hgetall(name="GENERAL_CFG")
        eth_cfg = redis_cli.hgetall(name="ETHERNET_CFG")
 
        dev_status["dev_name"] = gen_cfg["rtu_id"]
        dev_status["dev_loc"] = gen_cfg["rtu_loc"]
        dev_status["def_inf"] = "Ethernet1"
        dev_status["eth1_ip"] = eth_cfg["eth1_ip_addr"]
        dev_status["eth2_ip"] = eth_cfg["eth2_ip_addr"]
        dev_status["eth1_gw"] = eth_cfg["eth1_gateway"]
        dev_status["eth2_gw"] = eth_cfg["eth2_gateway"]


        time_= os.popen('date +"%d-%B-%Y  %H:%M:%S"').read()
        dev_status["rtu_time"] = time_
 
        time1_ = os.popen('cat /proc/uptime').readline()
        uptime_in_seconds = time1_[:time1_.index('.')]
        up_time_formatted=format_time(int(uptime_in_seconds))
       
        dev_status["dev_up_time"] = up_time_formatted
        main_dict["device_status"] = dev_status
        mem_status= {}
        mem_status["num_procs"]= os.popen("ps | wc -l").read()
        mem_usage= os.popen("top -n 1 | grep Mem").read()
        mem_used=int(mem_usage[ mem_usage.find("Mem: ")+5 : mem_usage.find("K used")])
        mem_avail=int(mem_usage[ mem_usage.find("used, ")+6 : mem_usage.find("K free")])

        mem_used=round( (mem_used/1024.0), 2)
        mem_avail= round((mem_avail/1024.0), 2)
        
        mem_status["mem_used"]= str(mem_used)+"  MB"
        mem_status["mem_avail"]=str(mem_avail)+" MB"
        mem_status["tot_mem"]= str(round(( mem_used + mem_avail) , 2))+" MB" 
 
        main_dict["mem_status"] = mem_status
 
        main_dict["status"] = "found"
        resp = json.dumps(main_dict)
        end=datetime.now()
        difference_1=difference(start,end,fn)
        print(difference_1)
   
        return Response(resp, mimetype='application/json')
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)
    
    
def Traffic_Monitor():
    fn= "Traffic_Monitor()"
    global ser_err   
    try:
        start=datetime.now()
        args= request.args


        uniq_id= int(args.get("id",0))
        port= int(args.get("port",0)) 
        dev_type=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"device_type")
      
        if dev_type=="1":
        
            result=Traffic_MOD_Monitor(port,uniq_id)
         
        elif dev_type=="2":
          
            result= Traffic_103_Monitor(port,uniq_id)
        else:
            result={"status":"INVALID DEVICE TYPE FOUND !"}
        end=datetime.now()
        difference(start,end,fn)   
    #    print(result) 
        return Response(json.dumps(result), mimetype='application/json')
            
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
  
def Traffic_IOCARD_Monitor():
    fn= "Traffic_IOCARD_Monitor()"
    global ser_err
    try:
        start=datetime.now()
        Lines= []
        main_dict= {"status":"found", "proto":"io_cards"}
        args= request.args

        uniq_id= int(args["id"])
        
        if exists("./usr/cms/log/da_module_packets.log"):
            with open('./usr/cms/log/da_module_packets.log', 'r') as file:
                Lines =[ x.strip().split('\t') for x in file]
            
        if Lines != []:
         
            msg_details= _IO_Parse_File_Data(Lines, uniq_id)
            main_dict["msg_details"]= msg_details

            resp= json.dumps(main_dict)
            return Response(resp, mimetype='application/json')

        if exists("/usr/cms/log/da_module_packets_bak.log"):
            with open('/usr/cms/log/da_module_packets_bak.log', 'r') as file1:
                Lines = [ x.strip().split('\t') for x in file1]
          
        if Lines != []:
            msg_details= _IO_Parse_File_Data(Lines,uniq_id)
            main_dict["msg_details"]= msg_details

            resp= json.dumps(main_dict)
            end=datetime.now()
            difference_1=difference(start,end,fn)
            # print(difference_1)
            return Response(resp, mimetype='application/json')
        else:
            resp= json.dumps({"status":"failed"})
            return Response(resp, mimetype='application/json')
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)

def Traffic_IEC104_Monitor():
    fn = "Traffic_IEC104_Monitor()"
    global ser_err
    try:
        start=datetime.now()
        Lines = []
        main_dict = {"status": "found", "proto": "iec104"}
        args = request.args

        uniq_id = int(args["id"])

        if exists("/usr/cms/log/104sProc_packets.log"):
            with open('/usr/cms/log/104sProc_packets.log', 'r') as file:
                Lines = [x.strip().split('\t') for x in file]

        if Lines != []:
          
            msg_details = _IEC104_Parse_File_Data(Lines, uniq_id)
            main_dict["msg_details"] = msg_details

            resp = json.dumps(main_dict)
            end=datetime.now()

            difference_1=difference(start,end,fn)
            # print(difference_1)
            return Response(resp, mimetype='application/json')

        if exists("/usr/cms/log/104sProc_packets_bak.log"):
          
            with open('/usr/cms/log/104sProc_packets_bak.log', 'r') as file1:
                Lines = [x.strip().split('\t') for x in file1]
            logger(Lines)

        if Lines != []:
          
            msg_details = _IEC104_Parse_File_Data(Lines, uniq_id)
            main_dict["msg_details"] = msg_details
            resp = json.dumps(main_dict)
         
            return Response(resp, mimetype='application/json')
        else:
            logwarn(
                "Traffic_IEC104_Monitor: NO DATA WERE FOUND IN BOTH THE LOG FILES....")
            resp = json.dumps({"status": "failed"})
            return Response(resp, mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)

def Service_Info():
    fn= "Service_Info()"
    try:
        start=datetime.now()
        global ser_err

        ser_lis= []

        with open("/www/service_info.txt","r") as json_file:
            ser_lis= json.load(json_file)

        main_dict= {}
        main_dict["services"]= ser_lis
        main_dict["status"]= "found"

        resp= json.dumps(main_dict)
        end=datetime.now()
        difference(start,end,fn)
   
        return Response(resp, mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)

def Log_For_Service():
    fn= "Log_For_Service()"
    try:
        start=datetime.now()
        global ser_err

        login_dict= json.loads(request.data)

        user_name= login_dict["name"]
        given_pswd= login_dict["password"]

        log_dict= {}
        if user_name == "Admin" or user_name == "admin":
            if given_pswd == "rtuadmin":
                log_dict["status"]= "success"
            else:
                log_dict["status"]= "Invalid password"
        else:
            log_dict["status"]= "Opps! Unauthorized user."

        resp= json.dumps(log_dict)
        end=datetime.now()
        difference(start,end,fn)
        return Response(resp, mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
   
def Post_Service_Info():
    fn= "Post_Service_Info()"
    try:
        start=datetime.now()
        global ser_err, post_resp
        
        response= {}
        add_dict= json.loads(request.data)

        with open("/www/service_info.txt","r") as json_file:
            data= json.load(json_file)
            data.insert(0, add_dict)

        with open("/www/service_info.txt","w") as json_file:
            json.dump(data, json_file)

        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps({"status":"success"}), mimetype='application/json')
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)

def Download_Config():
    fn= "Download_Config()"
    # global ser_err, download_file, cp_upload_folder
    global ser_err, download_file
    try:
        start=datetime.now()
        main_dict= {}
        sh_file_path= "/usr/cms/bin/get_apply_config.sh"

        if exists(sh_file_path):
            os.system("/usr/cms/bin/get_apply_config.sh 0")
            main_dict["status"]= "found"
            main_dict["file_path"]= download_file
        else:
            main_dict["status"]= "Server Error! Script file is not found"
        
        resp= json.dumps(main_dict)
       
        end=datetime.now()
        difference(start,end,fn)
        return Response(resp, mimetype='application/json')
       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)

def Config_Upload():
    '''Accepts config.tar file and validate!'''
    fn = "config_upload()"
    global upload_folder, ser_err
    try:
      
        start=datetime.now()

       
        os.system("mkdir -p {}".format(upload_folder))
       
        if(len(request.files)  != 1 ):
            logwarn("File length not matched, more than one file received.")
            resp = json.dumps({'info':'warning','status' : 'Please select Valid config File!!!'})
            return Response(resp, mimetype='application/json', status= 400)


        if 'config_file' not in request.files:
           
            logwarn("Config File not found : config.cfg!!!")
            resp = json.dumps({'info':'warning','status' : 'Config File not found : config.cfg!!!'})
            return Response(resp, mimetype='application/json', status= 400)


        config_file= request.files['config_file']

        if config_file.filename == '':
            logwarn("No file selected for uploading")
            resp = json.dumps({'info':'warning','status': 'No file selected for uploading'})
            return Response(resp, mimetype='application/json', status= 400)


        config_file_name= secure_filename(config_file.filename)
        tar_file_full_path= os.path.join(upload_folder, config_file_name)
        config_file.save(tar_file_full_path)

        config_tar = tarfile.open(tar_file_full_path)
        config_tar.extractall(upload_folder)
        config_tar.close()

        os.remove(tar_file_full_path)

        config_file_full_path = os.path.join(upload_folder, 'rtu2000.cfg')
        checksum_file_full_path = os.path.join(upload_folder, 'checksum')


        if os.path.exists(config_file_full_path) == False:
            # print("rtu2000.cfg not found!!")
            logerr("rtu2000.cfg not found!!!")
            os.remove(checksum_file_full_path)
            resp = json.dumps({'info':'warning','status' : 'File not found!'})
            return Response(resp, mimetype='application/json', status= 400)

        if os.path.exists(checksum_file_full_path) == False:
            # print("checksum file not found!")
            logerr("checksum file not found!!!")
            os.remove(config_file_full_path)
            resp = json.dumps({'info':'warning','status' : 'File not found!!' })
            return Response(resp, mimetype='application/json', status= 400)

        
        calculated_md5= hashlib.md5(open(config_file_full_path,'rb').read()).hexdigest()
        received_md5= open(checksum_file_full_path,'rb').read()

        os.remove(checksum_file_full_path)

       
        if received_md5.decode().strip("\n") == calculated_md5:
            os.system("/usr/cms/bin/get_apply_config.sh 1")
            resp = json.dumps({'info':'success','status' : 'Config File successfully uploaded' , 'status_code' : 200})
            end=datetime.now()
            difference(start,end,fn)

          
            os.remove(config_file_full_path)
            history_file_name = 'upload_history.txt'
            history_file_path = os.path.join(upload_folder, history_file_name)
            
           
            with open(history_file_path, 'a') as file:
                file.write("{} {}\n".format(datetime.now(),config_file_name))
                file.close()
         

            return Response(resp, mimetype='application/json')

        else:
            os.remove(config_file_full_path)
            resp = json.dumps({'info':'warning','status' : 'Checksum not matched!!!' })
            return Response(resp, mimetype='application/json', status= 400)
      
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr('%s Error on line number : %s : %s' %(fn , exc_tb.tb_lineno, e) )
        logerr("---------------------------------")

        return Response(ser_err, mimetype='application/json', status= 400)

def Upload_Firmware():
    fn= "Upload_Firmware()"
    global ser_err
    try: # print(datetime.now())
        # time.sleep(70)
        # resp = json.dumps({'info':'success','status' : 'Firmware File successfully uploaded' , 'status_code' : 200})
        # print(resp)
        # return Response(resp, mimetype='application/json')
    
        start=datetime.now()
       
        # print("---------upload firmwware---------------",request.files)
        if(len(request.files)  != 1 ):
            logerr("Multiple files were selected or Invalid config file selected!!!")
            resp = json.dumps({'info':'warning','status' : 'Multiple files were selected or Invalid config file selected!'})
            return Response(resp, mimetype='application/json', status= 400)
       
     
        if 'fm_file' not in request.files:
            logerr("Opps! Firmware File is not found!!!")
            resp = json.dumps({'info':'warning','status' : 'Opps! Firmware File is not found'})
            return Response(resp, mimetype='application/json', status= 400)
       
        fm_file = request.files['fm_file']
       
        # print("--fm file name--1------",fm_file)
 
        if fm_file.filename == '':
            resp = json.dumps({'info':'warning','status' : 'No file selected for uploading'})
            return Response(resp, mimetype='application/json', status= 400)
 
        fm_file_name= secure_filename(fm_file.filename)
       
        # print("--fm file name--2------",fm_file_name)
       
        fm_file_full_path= os.path.join(fm_upload_folder, fm_file_name)
        fm_file.save(fm_file_full_path)
       
        # print("--fm_file_full_path--3------",fm_file_full_path)
 
     
        # config_tar = tarfile.open(fm_file_full_path) ##sanjay--
        os.system("tar -xf {} -C {}".format(fm_file_full_path,fm_upload_folder))
        
        os.system("df")
        os.system("ls -al {}".format(fm_upload_folder))
        # print("888888888888888888888888888888888888888888888888888888888888888888888888")
        os.remove(fm_file_full_path)
        os.system("df")
        os.system("ls -al {}".format(fm_upload_folder))


        # return Response({"status":"success"}, mimetype='application/json', status= 400)
       
        # print("------------------config tar------",config_tar)  ##sanjay--
        # config_tar.extractall(fm_upload_folder)  ##sanjay--
        # config_tar.close()  ##sanjay--
       
        # print("--fm file name--4------",fm_file_name)
 
        fm_tar_path = os.path.join(fm_upload_folder, 'firmware.tar')
        # print("-----Firmware.tar path-------------->",fm_tar_path)

        checksum_file_path = os.path.join(fm_upload_folder, 'checksum')
        # print("-----checksum path-------------->",checksum_file_path)

        install_file_path = os.path.join(fm_upload_folder, 'install.sh')
        # print("-----install.sh path-------------->",install_file_path)

        if os.path.exists(fm_tar_path) == False:
            logerr("Firmware.tar not exist!!!")
            os.remove(checksum_file_path)
            os.remove(install_file_path)
            resp = json.dumps({'info':'warning','status' : 'Firmware.tar not found!!!'})
            return Response(resp, mimetype='application/json', status= 400)
 
        if os.path.exists(checksum_file_path) == False:
            logerr("checksum file not exist!!!")
            os.remove(fm_tar_path)
            os.remove(install_file_path)
            resp = json.dumps({'info':'warning','status' : 'checksum file not found!!!' })
            return Response(resp, mimetype='application/json', status= 400)

        if os.path.exists(install_file_path) == False:
            logerr("install.sh file not exist!!!")
            os.remove(fm_tar_path)
            os.remove(checksum_file_path)
            resp = json.dumps({'info':'warning','status' : 'Install schript file not found!!!' })
            return Response(resp, mimetype='application/json', status= 400)
        
        # print("--- giving permission....")
        os.system("chmod +x {}".format(install_file_path))
        os.system("chmod +x {}".format(fm_tar_path))
        os.system("chmod +x {}".format(checksum_file_path))

        # print("")
        # print("")
        os.system("df")
        # print("")
        # print("")

        # print("--------------RUNNING SCHRIPT FILE ------------------------")
        ret_val = os.system("{} -m 1".format(install_file_path))
        # print("---------------ret_val----->",ret_val)
        exit_code = ret_val >> 8
        # print("---------------exit_code----->",exit_code)

        if exit_code == 1:
            os.remove(fm_tar_path)
            os.remove(checksum_file_path)
            os.remove(install_file_path)
            # print("---------------- sh file giving error so removing -->",fm_tar_path)
            resp = json.dumps({'info':'warning','status':"Checksum not matched !!!" , 'status_code' : 400})
            return Response(resp, mimetype='application/json')
        elif exit_code == 2:
            os.remove(fm_tar_path)
            os.remove(checksum_file_path)
            os.remove(install_file_path)
            # print("---------------- sh file giving error so removing -->",fm_tar_path)
            resp = json.dumps({'info':'warning','status':"Firmware Extraction Failed !!!" , 'status_code' : 400})
            return Response(resp, mimetype='application/json')
        elif exit_code == 3:
            os.remove(fm_tar_path)
            os.remove(checksum_file_path)
            os.remove(install_file_path)
            # print("---------------- sh file giving error so removing -->",fm_tar_path)
            resp = json.dumps({'info':'warning','status':"Can't Launch Redis server !!!" , 'status_code' : 400})
            return Response(resp, mimetype='application/json')
        
        # print("-------------Return Success-------")
        resp = json.dumps({'info':'success','status' : 'Firmware File successfully uploaded' , 'status_code' : 200})
        # print("-------------firmware-------------",resp)
 
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)


def upstream_status():
    fn="upsream_status"
    global ser_err
    try:
        start=datetime.now()
        upstream_details=redis_cli.hget(name="UPSTREAM_STATUS" , key="status")
       
        upstream_details_loaded=json.loads(upstream_details)
        if upstream_details_loaded == "":
            return Response(json.dumps({"status":"not found"}), mimetype='application/json')  
       
        if upstream_details_loaded["MasterConnStatus"]=="DOWN":
            status_down = {
                "status":"found",
                "MasterConnStatus":"DOWN",
                "NumConnections":"0",
                "Master_details":[]
            }
            return Response(json.dumps(status_down), mimetype='application/json')  
       
       
        result_dict={
            'MasterConnStatus': upstream_details_loaded["MasterConnStatus"],
            'NumConnections': upstream_details_loaded["NumConnections"],
            'Master_details':[]}
       
        if int(upstream_details_loaded["NumConnections"])>len(upstream_details_loaded["Master_details"]):
            return Response(json.dumps({"status":"Invalid Input Found"}), mimetype='application/json')
     
        for i in range(int(upstream_details_loaded["NumConnections"])):
            temp_dict={}
       
            master_dict= upstream_details_loaded["Master_details"][i]
            for key in master_dict:
         
                if key =="LastMsgRecvTime" :
                    datetime_val=upstream_decode(master_dict[key])
                    temp_dict[key] =datetime_val.strftime("%d-%m-%Y %H:%M:%S")
                   
                elif key == "MasterConnTime":
                    datetime_val=upstream_decode(master_dict[key])
                    temp_dict[key]=datetime_val.strftime("%d-%m-%Y %H:%M:%S")
                   
                elif key =="ConnUPTime":
                    min_uptime=format_time(int(master_dict[key]))      
                    temp_dict[key]  =min_uptime
                else:
                    temp_dict[key]  =master_dict[key]
           
            result_dict["Master_details"].append(temp_dict)
                       
           
        result_dict["status"]="found"  
        end=datetime.now()
        difference(start,end,fn)
      
        return Response(json.dumps(result_dict), mimetype='application/json')      
   
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' %
               (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)
        
def RbootUnit():
    fn="RbootUnit()"
    global post_resp
    try:
        start=datetime.now()
      
        dict_device_status={
            "last_restart_reason":"Initiated by web interface",
            "last_restart_time": start.strftime("%Y-%m-%d %H:%M:%S")
        }
        redis_cli.hmset(name="DEVICE_STATUS",mapping=dict_device_status)
        reboot_command = '/usr/cms/bin/save_reboot_log.sh "Device rebooted Gracefully by user via Web interface"'
        os.system(reboot_command)
        os.system('reboot')
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps({"status":"success"}), mimetype='application/json')
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    

    
    

def summary_page():
    fn="summary_page_104"
    try:
        start=datetime.now()
        type=request.args.get("type")
        
      
        if type=="IO":
           
            num_card = int(redis_cli.hget("IO_CARDS_CFG", "num_cards") or 0)
            final_list = []

            for idx in range(1, num_card + 1):
                num_points = redis_cli.hget("IO_CARD_{}_CFG".format(idx),"num_points")  # fetch entire hash at once
                
                num_points = int(num_points or 0)
                for slot in range(1, num_points + 1):
                    map_proto,name_id = redis_cli.hmget("IO_CARD_{}_CFG".format(idx),"map_proto_{}".format(slot),"name_id_{}".format(slot))
                    data_type,group_mask,class_mask,ioa_card = redis_cli.hmget("IEC104_IO_CARDS_MAP_CFG","data_type_{}_{}".format(idx, slot),"grp_mask_{}_{}".format(idx, slot),"class_mask_{}_{}".format(idx, slot),"ioa_{}_{}".format(idx, slot))
                    map_proto = map_proto
                    name_id = name_id

                    if map_proto == "1":
                        dict_map = {
                            "unique_key": "{}_{}".format(idx, slot),
                            "slot_no": "Slot {}".format(idx),
                            "slot_name": name_id,
                            "type": data_type,
                            "group_mask": group_mask,
                            "class_mask": class_mask,
                            "ioa": ioa_card
                        }
                        final_list.append(dict_map)

        elif type=="mod_tcp":
            num_of_devices=redis_cli.hget("MODTCP_CFG","num_modtcp_slaves")
            final_list=[]
            for dev_id in range(1,int(num_of_devices)+1):
                enable_device,num_objs,dev_name,loc_name=redis_cli.hmget("MODTCP_CFG","enable_device_{}".format(dev_id),"num_objs_{}".format(dev_id),"dev_name_{}".format(dev_id),"loc_name_{}".format(dev_id))
                if enable_device=="1":
                    for reg_id in range(1,int(num_objs or 0)+1):
                        map_proto=redis_cli.hget("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),"map_proto_{}_{}".format(dev_id,reg_id))
                        if map_proto=="1":
                            reg_name,data_type,group_mask,class_mask,ioa_modtcp=redis_cli.hmget("IEC104_MODTCP_MAP_CFG","name_id_{}_{}".format(dev_id,reg_id),"func_code_{}_{}".format(dev_id,reg_id),"grp_mask_{}_{}".format(dev_id,reg_id),"class_mask_{}_{}".format(dev_id,reg_id),"ioa_{}_{}".format(dev_id,reg_id))
                            dict_map={
                            "unique_key":"{}_{}".format(dev_id,reg_id),
                            "dev_id":dev_id,
                            "dev_name":dev_name,
                            "loc_name":loc_name,
                            "reg_name":reg_name,
                            "type":data_type,
                            "group_mask":group_mask,
                            "class_mask":class_mask,
                            "ioa":ioa_modtcp
                            }
                            print(dict_map)
                            final_list.append(dict_map)

        else:
           
           
                device_type,num_dev=redis_cli.hmget("SERIAL_PORT_{}_CFG".format(type),"device_type","num_dev")

                final_list=[]
                if device_type=="1":
                   for idx in range(1,int(num_dev)+1):
                        enable_device,num_points,dev_name,loc_name=redis_cli.hmget("SERIAL_PORT_{}_CFG".format(type),"enable_device_{}".format(idx),"num_points_{}".format(idx),"dev_name_{}".format(idx),"loc_name_{}".format(idx))
                        if enable_device=="1":
                            for slot in range(1,int(num_points)+1):
                                name_id,map_proto=redis_cli.hmget("PORT_{}_MODBUS_DEV_{}_CFG".format(type,idx),"name_id_{}".format(slot),"map_proto_{}".format(slot))
                                data_type,group_mask,class_mask,ioa_modbus=redis_cli.hmget("IEC104_MODBUS_MAP_CFG","data_type_{}_{}_{}".format(type,idx,slot),"grp_mask_{}_{}_{}".format(type,idx,slot),"class_mask_{}_{}_{}".format(type,idx,slot),"ioa_{}_{}_{}".format(type,idx,slot))
                                if map_proto=="1":
                                    dict_map={
                                    "unique_key":"{}_{}".format(idx,slot),
                                    "dev_id":idx,
                                    "dev_name":dev_name,
                                    "reg_name":name_id,
                                    "loc_name":loc_name,
                                    "type":data_type,
                                    "group_mask":group_mask,
                                    "class_mask":class_mask,
                                    "ioa":ioa_modbus
                                    }
                                    final_list.append(dict_map)
               
           
                elif device_type=="2":
                    for idx in range(1,int(num_dev)+1):
                        enable_device,num_points,dev_name,loc_name=redis_cli.hmget("SERIAL_PORT_{}_CFG".format(type),"enable_device_{}".format(idx),"num_points_{}".format(idx),"dev_name_{}".format(idx),"loc_name_{}".format(idx))
                        if enable_device=="1":
                            for slot in range(1,int(num_points)+1):
                                num_objs,map_proto,asdu_name=redis_cli.hmget("PORT_{}_IEC103_DEV_{}_CFG".format(type,idx),"num_objs_{}".format(slot),"map_proto_{}".format(slot),"asdu_name_{}".format(slot))
                                if map_proto=="1":
                                    for pts in range (1, int(num_objs)+1):
                                        data_type,group_mask,class_mask,ioa_103,map_enable=redis_cli.hmget("IEC104_IEC103_MAP_CFG","data_type_{}_{}_{}_{}".format(type,idx,slot,pts),"grp_mask_{}_{}_{}_{}".format(type,idx,slot,pts),"class_mask_{}_{}_{}_{}".format(type,idx,slot,pts),"ioa_{}_{}_{}_{}".format(type,idx,slot,pts),"map_enable_{}_{}_{}_{}".format(type,idx,slot,pts))
                                        if map_enable=="1":
                                            dict_map={}
                                            dict_map["unique_key"]="{}_{}".format(idx,slot)
                                            dict_map ["dev_id"]=idx
                                            dict_map["dev_name"]=dev_name
                                            dict_map["reg_name"]=asdu_name
                                            dict_map["loc_name"]=loc_name
                                            dict_map["IEC_points"]="{}_{}_{}".format(idx,slot,pts)
                                            dict_map["type"]=data_type
                                            dict_map["group_mask"]=group_mask
                                            dict_map["class_mask"]=class_mask
                                            dict_map["ioa"]=ioa_103
                                            final_list.append(dict_map)

               
        # current_dir = os.path.dirname(os.path.abspath(__file__))
        # print("current",current_dir)
        # config_path = os.path.join( current_dir,"static", "config")
        # if not os.path.exists(config_path):
        #     os.makedirs(config_path)
        # file_path = os.path.join(config_path, "{}_default_summary_page.json".format(type))
        # with open(file_path, "w") as f:
        #     json.dump(final_list, f, indent=4)
        # print("File created at:", file_path)
        # # return Response(json.dumps(list_all), mimetype='application/json')      
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps({"status":"found","details":final_list}), mimetype='application/json')
               
 
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
   
   
       
def Delete_Config_File():
    fn="Delete_Config_File()"
    try:
        global download_file
        main_dict= {}
    
        if exists(download_file):
            os.remove(download_file)
            main_dict["status"]= "success"
        else:
            main_dict["status"]= "File is still existing"
            logwarn("Delete config file is failed. In fn- Delete_Config_File()")

        resp= json.dumps(main_dict)
        return Response(resp, mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)



def ioa_validation_get():
    fn="ioa_validation()"
    try:
        port_modbus=request.args.get("modbus")
        port_iec103=request.args.get("iec103")
        start=datetime.now()
        # modbus=redis_cli.hgetall("IEC104_MODBUS_MAP_CFG")
        # modtcp=redis_cli.hgetall("IEC104_MODTCP_MAP_CFG")
        # iec103=redis_cli.hgetall("IEC104_IEC103_MAP_CFG")
        # card=redis_cli.hgetall("IEC104_IO_CARDS_MAP_CFG")
     
        total_cards=redis_cli.hget("IO_CARDS_CFG","num_cards")
        total_dev_103=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port_iec103),"num_dev")
        total_dev_modbus=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port_modbus),"num_dev")
        total_dev_modtcp=redis_cli.hget("MODTCP_CFG","num_modtcp_slaves")
        end=datetime.now()
        difference(start,end,fn)
        final_list=[]
        for card in range(1,int(total_cards)):
                total_pin=redis_cli.hget("IO_CARDS_{}_CFG".format(card),"num_points")

                for pin in range(1,int(total_pin or 0)):
                    name,ioa=redis_cli.hmget("IEC104_IO_CARDS_MAP_CFG","name_id_{}_{}".format(card,pin),"ioa_{}_{}".format(card,pin))
                    if card["map_proto_{}_{}".format(card,pin)]=="1":
                        card_dict={
                        "id":"Io_{}_{}".format(card,pin),
                        "title":"I/O",
                        "pin":"Slot{}".format(card),
                        "name":name,
                        "ioa":ioa
                        }
                        final_list.append(card_dict)
 
        for dev in range(1,int(total_dev_modtcp)+1):
              
                num_objs=redis_cli.hget("MODTCP_CFG","num_objs_{}".format(dev))
                for reg in range(1,int(num_objs)+1) :
                    map_proto=redis_cli.hget("MODTCP_CFG","map_proto_{}_{}".format(dev,reg))
                    regname,ioa=redis_cli.hmget("IEC104_MODTCP_MAP_CFG","name_id_{}_{}".format(dev,reg),"ioa_{}_{}".format(dev,reg))
                    if map_proto=="1":
                        modbus_dict={
                        "id":"MODTCP_{}_{}".format(dev,reg),
                        "title":'MODTCP',
                        "type":'MODTCP',
                        'reg_name':regname,
                        "ioa":ioa
                        }
                        final_list.append(modbus_dict)  
 
        for dev in range(1,int(total_dev_modbus)+1):
                    total_reg_modbus=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port_modbus),"num_points_{}".format(dev))
                    for reg in range(1,int(total_reg_modbus)+1):
                        # if modbus["map_proto_{}_{}_{}".format(port_modbus,dev,reg)]=="1":
                            regname,ioa=redis_cli.hmget("IEC104_MODBUS_MAP_CFG","name_id_{}_{}_{}".format(port_modbus,dev,reg),"ioa_{}_{}_{}".format(port_modbus,dev,reg))
                            modbus_dict={
                            "id":"MOD_{}_{}_{}".format(port_modbus,dev,reg),
                            "title":'Port {}'.format(port_modbus),
                            "type":'MODBUS',
                            'reg_name':regname,
                            "ioa":ioa
                            }
                            final_list.append(modbus_dict)      
        
        for dev in range (1,int(total_dev_103 or 0)):
                total_reg_103,devname=redis_cli.hmget("SERIAL_PORT_{}_CFG".format(port_iec103),"num_points_{}".format(dev),"dev_name_{}".format(dev))
                for reg in range(1,int(total_reg_103)+1):
                        total_points_103,asdu_name=redis_cli.hmget("PORT_{}_IEC103_DEV_{}_CFG".format(port_iec103,dev),"num_objs_{}".format(reg),"asdu_name_{}_{}_{}".format(port_iec103,dev,reg))
                        for point in range(1,int(total_points_103)):
                            ioa,map_proto=redis_cli.hmget("IEC104_IEC103_MAP_CFG","ioa_{}_{}_{}_{}".format(port_iec103,dev,reg,point),"map_proto_{}_{}_{}".format(port_iec103,dev,reg))
                            if map_proto=="1":
                                iec_dict={
                                        "id":'IEC103_{}_{}_{}_{}'.format(port_iec103,dev,reg,point),
                                        "title":'Port {}'.format(port_iec103),
                                        "type":'IEC103',
                                        "dev_name":devname,
                                        'reg_name':asdu_name,
                                        "ioa":ioa
                                        }
                                final_list.append(iec_dict)      
               
        list_all ={
            "status":"found",
            "ioa_det":final_list
        }
        # folder_path =Path(r"C:\Users\Admin\OneDrive - Creative Micro Systems\currrently_working\RTU2000\RTU2000_ph2\static\dist\static\config")
        # file_path = folder_path / "config_data.json"
        # with open(file_path, "w") as f:
        # #    json.dump(list_all, f, indent=4)
        # folder_path = r"C:\Users\Admin\OneDrive - Creative Micro Systems\currrently_working\RTU2000\RTU2000_ph2\static\dist\static\config"
        # file_path = os.path.join(folder_path, "config_data.json")
        # os.makedirs(folder_path, exist_ok=True)
        # with open(file_path, "w") as f:
        #     json.dump(list_all, f, indent=4)
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps(list_all), mimetype='application/json')
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    

def ioa_validation_pipe():
    fn = "ioa_validation()"
    try:
        port_modbus = request.args.get("modbus")
        port_iec103 = request.args.get("iec103")
        start = datetime.now()

        # ---- Step 1: Fetch all hashes in one pipeline ----
        pipe = redis_cli.pipeline()
        pipe.hgetall("IEC104_MODBUS_MAP_CFG")
        pipe.hgetall("IEC104_MODTCP_MAP_CFG")
        pipe.hgetall("IEC104_IEC103_MAP_CFG")
        pipe.hgetall("IEC104_IO_CARDS_MAP_CFG")
        pipe.hgetall("SERIAL_PORT_{}_CFG".format(port_iec103))
        pipe.hgetall("SERIAL_PORT_{}_CFG".format(port_modbus))
        pipe.hgetall("MODTCP_CFG")

        modbus, modtcp, iec103, card, dev_103, dev_modbus, dev_modtcp = pipe.execute()

        final_list = []

        # ---- Step 2: IO CARD mapping ----
        for key, value in card.items():
            if key.startswith("map_proto_"):
                _, _, slot, pinno = key.split("_")
                if card.get("map_proto_{}_{}".format(slot, pinno)) == "1":
                    card_dict = {
                        "id": "Io_{}_{}".format(slot, pinno),
                        "title": "I/O",
                        "pin": "Slot{}".format(slot),
                        "name": card.get("name_id_{}_{}".format(slot, pinno), "undefined"),
                        "ioa": card.get("ioa_{}_{}".format(slot, pinno), "undefined"),
                    }
                    final_list.append(card_dict)

        # ---- Step 3: MODTCP devices ----
        num_slaves = int(dev_modtcp.get("num_modtcp_slaves", 0))
        for dev in range(1, num_slaves + 1):
            if dev_modtcp.get("enable_device_{}".format(dev), "1") != "1":
                continue
            num_objs = int(dev_modtcp.get("num_objs_{}".format(dev), 0))
            for reg in range(1, num_objs + 1):
                if modtcp.get("map_proto_{}_{}".format(dev, reg), "0") == "1":
                    modbus_dict = {
                        "id": "MODTCP_{}_{}".format(dev, reg),
                        "title": "MODTCP",
                        "type": "MODTCP",
                        "reg_name": modtcp.get("name_id_{}_{}".format(dev, reg), "undefined"),
                        "ioa": modtcp.get("ioa_{}_{}".format(dev, reg), "undefined"),
                    }
                    final_list.append(modbus_dict)

        # ---- Step 4: MODBUS devices ----
        for key, value in modbus.items():
            if key.startswith("map_proto_"):
                _, _, port, dev, reg = key.split("_")
                if modbus.get("map_proto_{}_{}_{}".format(port_modbus, dev, reg), "0") == "1":
                    modbus_dict = {
                        "id": "MOD_{}_{}_{}".format(port_modbus, dev, reg),
                        "title": "Port {}".format(port_modbus),
                        "type": "MODBUS",
                        "reg_name": modbus.get("name_id_{}_{}_{}".format(port_modbus, dev, reg), "undefined"),
                        "ioa": modbus.get("ioa_{}_{}_{}".format(port_modbus, dev, reg), "undefined"),
                    }
                    final_list.append(modbus_dict)

        # ---- Step 5: IEC103 devices ----
        num_dev_103 = int(dev_103.get("num_dev", 6))
        for dev in range(1, num_dev_103 + 1):
            for key, value in iec103.items():
                if key.startswith("map_enable_{}_{}".format(port_iec103, dev)):
                    try:
                        _, _, port, dev, reg, point = key.split("_")
                    except ValueError:
                        continue

                    if iec103.get("map_proto_{}_{}_{}".format(port, dev, reg), "0") == "1":
                        iec_dict = {
                            "id": "IEC103_{}_{}_{}_{}".format(port, dev, reg, point),
                            "title": "Port {}".format(port),
                            "type": "IEC103",
                            "dev_name": iec103.get("dev_name_{}_{}".format(port, dev), "undefined"),
                            "reg_name": iec103.get("asdu_name_{}_{}_{}".format(port, dev, reg), "undefined"),
                            "ioa": iec103.get("ioa_{}_{}_{}_{}".format(port, dev, reg, point), "undefined"),
                        }
                        final_list.append(iec_dict)

        # ---- Step 6: Build Final Response ----
        list_all = {
            "status": "found",
            "ioa_det": final_list,
        }

        end = datetime.now()
        difference(start, end, fn)

        return Response(json.dumps(list_all), mimetype="application/json")

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr("{} Error on line {}: {}".format(fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype="application/json", status=400)
  
def ioa_validation():
    fn = "ioa_validation()"
    try:
        port_modbus = request.args.get("modbus")
        port_iec103 = request.args.get("iec103")
        start = datetime.now()

        # === Fetch initial counts using pipeline ===
        pipe = redis_cli.pipeline()
        pipe.hget("IO_CARDS_CFG", "num_cards")
        pipe.hget("SERIAL_PORT_{}_CFG".format(port_iec103), "num_dev")
        pipe.hget("SERIAL_PORT_{}_CFG".format(port_modbus), "num_dev")
        pipe.hget("MODTCP_CFG", "num_modtcp_slaves")
        total_cards, total_dev_103, total_dev_modbus, total_dev_modtcp = pipe.execute()

        final_list = []

        # === I/O Cards ===
        # print(total_cards,total_dev_modtcp)
        if total_cards:
            pipe = redis_cli.pipeline()
            for card in range(1, int(total_cards)+1):
                pipe.hget("IO_CARD_{}_CFG".format(card), "num_points")
            total_pins_list = pipe.execute()

            # print("total pin=====",total_pins_list)

            for card, total_pin in enumerate(total_pins_list, start=1):

                # print(card,total_pin)

                if not total_pin:
                    continue
                pipe = redis_cli.pipeline()
                for pin in range(1, int(total_pin)):
                    pipe.hmget("IEC104_IO_CARDS_MAP_CFG", 
                               "name_id_{}_{}".format(card, pin),
                               "ioa_{}_{}".format(card, pin))
                    pipe.hget("IO_CARD_{}_CFG".format(card), "map_proto_{}".format(pin))
                card_results = pipe.execute()
                # print ("card results",card_results)

                # Each pin has 2 results: hmget + hget
                for i in range(0, len(card_results), 2):
                    name_ioa = card_results[i]
                    map_proto = card_results[i + 1]
                    if not name_ioa or not map_proto:
                        continue
                    name, ioa = name_ioa
                    # print("==mapproto==",map_proto)
                    if map_proto == "1":
                        card_dict = {
                            "id": "Io_{}_{}".format(card, (i // 2) + 1),
                            "title": "I/O",
                            "pin": "Slot{}".format(card),
                            "name": name,
                            "ioa": ioa
                        }
                        final_list.append(card_dict)
                        # print(card_dict)

        # === MODTCP Devices ===
        if total_dev_modtcp:
            for dev in range(1, int(total_dev_modtcp) + 1):
                num_objs , enable_dev,dev_name= redis_cli.hmget("MODTCP_CFG", "num_objs_{}".format(dev),"enable_device_{}".format(dev),"dev_name_{}".format(dev))
                if not num_objs:
                    continue

                pipe = redis_cli.pipeline()
                # print("num objs",num_objs)
                for reg in range(1, int(num_objs) + 1):
                    # pipe.hget("MODTCP_CFG", "map_proto_{}_{}".format(dev, reg))
                    pipe.hmget("IEC104_MODTCP_MAP_CFG",
                               "name_id_{}_{}".format(dev, reg),
                               "ioa_{}_{}".format(dev, reg),"map_proto_{}_{}".format(dev, reg))
                results = pipe.execute()

                # print(results)
               

                for i in range(0, len(results), 2):
                  
                    regname = results[i][0]
                    ioa = results[i][1]
                    map_proto=results[i][2]
                    print("results",[regname,ioa,map_proto])
                    if not name_ioa or not map_proto:
                        continue
                    # regname, ioa = name_ioa
                    if map_proto == "1":
                        modtcp_dict = {
                            "id": "MODTCP_{}_{}".format(dev, (i // 2) + 1),
                            "title": "MODTCP",
                            "type": "MODTCP",
                            "reg_name": regname,
                            "ioa": ioa,
                            "enable":enable_dev,
                            "dev_name":dev_name
                        }
                        final_list.append(modtcp_dict)

        # === MODBUS Devices ===
        if total_dev_modbus:
            for dev in range(1, int(total_dev_modbus) + 1):
                total_reg_modbus,enable_dev ,dev_name= redis_cli.hmget("SERIAL_PORT_{}_CFG".format(port_modbus),
                                                  "num_points_{}".format(dev),"enable_device_{}".format(dev),"dev_name_{}".format(dev))
                if not total_reg_modbus:
                    continue

                pipe = redis_cli.pipeline()
                for reg in range(1, int(total_reg_modbus) + 1):
                    pipe.hmget("IEC104_MODBUS_MAP_CFG",
                               "name_id_{}_{}_{}".format(port_modbus, dev, reg),
                               "ioa_{}_{}_{}".format(port_modbus, dev, reg))
                reg_results = pipe.execute()

                for reg, vals in enumerate(reg_results, start=1):
                    if not vals:
                        continue
                    regname, ioa = vals
                    modbus_dict = {
                        "id": "MOD_{}_{}_{}".format(port_modbus, dev, reg),
                        "title": "Port {}".format(port_modbus),
                        "type": "MODBUS",
                        "reg_name": regname,
                        "ioa": ioa,
                        "enable":enable_dev,
                        "dev_name":dev_name
                    }
                    final_list.append(modbus_dict)

        # === IEC103 Devices ===
        if total_dev_103:
            for dev in range(1, int(total_dev_103)):
                total_reg_103, devname,enable = redis_cli.hmget(
                    "SERIAL_PORT_{}_CFG".format(port_iec103),
                    "num_points_{}".format(dev),
                    "dev_name_{}".format(dev),
                    "enable_device_{}".format(dev)
                )

                if not total_reg_103:
                    continue

                for reg in range(1, int(total_reg_103) + 1):
                    total_points_103, asdu_name = redis_cli.hmget(
                        "PORT_{}_IEC103_DEV_{}_CFG".format(port_iec103, dev),
                        "num_objs_{}".format(reg),
                        "asdu_name_{}".format( reg)
                    )

                    if not total_points_103:
                        continue

                    pipe = redis_cli.pipeline()
                    for point in range(1, int(total_points_103)):
                        pipe.hmget("IEC104_IEC103_MAP_CFG",
                                   "ioa_{}_{}_{}_{}".format(port_iec103, dev, reg, point),
                                   "map_proto_{}_{}_{}".format(port_iec103, dev, reg))
                    point_results = pipe.execute()

                    for point, vals in enumerate(point_results, start=1):
                        if not vals:
                            continue
                        ioa, map_proto = vals
                        if map_proto == "1":
                            iec_dict = {
                                "id": "IEC103_{}_{}_{}_{}".format(port_iec103, dev, reg, point),
                                "title": "Port {}".format(port_iec103),
                                "type": "IEC103",
                                "dev_name": devname,
                                "reg_name": asdu_name,
                                "ioa": ioa,
                                "enable":enable,
                                "unique_key":'{}_{}'.format(dev,reg),
                            }
                            final_list.append(iec_dict)

        list_all = {
            "status": "found",
            "ioa_det": final_list
        }
    
        end = datetime.now()
        difference(start, end, fn)
        current_dir = os.getcwd()
        current_dir = os.path.dirname(os.path.abspath(__file__))
        print("current",current_dir)
        config_path = os.path.join( current_dir,"static", "config")
        if not os.path.exists(config_path):
            os.makedirs(config_path)
        file_path = os.path.join(config_path, "ioa_validation.json")
        with open(file_path, "w") as f:
            json.dump(list_all, f, indent=4)
        print("File created at:", file_path)
        return Response(json.dumps(list_all), mimetype='application/json')

    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(" {} Error on line number : {} : {}".format(fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status=400)
      
    
def port_status():
    fn=port_status
    try:
        start=datetime.now()
        port_type = request.args.get("port_type")
        port=request.args.get("port")
        # print("Port = ",port)
        
        if port_type=="modbus":
            hash="MODBUS_DEV_STATUS"
        if port_type=="iec103":
            hash="IEC103_DEV_STATUS"
            
        final=[]
        num_dev=redis_cli.hget("SERIAL_PORT_{}_CFG".format(port),"num_dev")
        for idx in range(1,int(num_dev)+1):
            status=redis_cli.hget(hash,"port_{}_dev_{}_comm_status".format(port,idx))
            dev_name,enable_device,num_points=redis_cli.hmget("SERIAL_PORT_{}_CFG".format(port),"dev_name_{}".format(idx),"enable_device_{}".format(idx),"num_points_{}".format(idx))
            config_info={
                "dev_name": dev_name,
                "enable_device":enable_device,
                "comm_status":status,
                "num_points":num_points,
                "dev_id":idx
            }
            final.append(config_info)
        end=datetime.now()
        difference(start,end,fn)
        if final==[]:
            return Response(json.dumps({"status":"not found","details":final}), mimetype='application/json')
        else:
            return Response(json.dumps({"status":"found","details":final}), mimetype='application/json')
        
        
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
def upstream_summary_of_status():
    fn=upstream_summary_of_status
    try:
        start=datetime.now()
    
        upstream_details=redis_cli.hget(name="UPSTREAM_STATUS" , key="status")
        if upstream_details==None:
            return Response(json.dumps({"status":"not found"}), mimetype='application/json')  
        
        upstream_details_loaded=json.loads(upstream_details)
        if upstream_details_loaded == "":
            return Response(json.dumps({"status":"not found"}), mimetype='application/json')  
        
        upstream_info=[{
            'MasterConnStatus': upstream_details_loaded["MasterConnStatus"],
            'NumConnections': upstream_details_loaded["NumConnections"]}]
        
        
        
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps({"status":"found","details":upstream_info}), mimetype='application/json')
       
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    

def vpn_cfg():
    fn=vpn_cfg
    try:
        if redis_cli.exists("VPN_CFG"):
            vpn_result=redis_cli.hgetall("VPN_CFG")
            result_dict={
                "tunnel_name" :vpn_result["tunnelName"],
                "pre_shared_key":vpn_result["preSharedKey"],
                "key_lifetime":vpn_result["keyLifeTime"],
                "remote_ip":vpn_result["rightIp"],
                "remote_subnet":vpn_result["rightSubnet"],
                "remote_id":vpn_result["rightId"],
                "reserved":"reserved",
                "local_subnet":vpn_result["leftSubnet"],
                "local_id":vpn_result["leftId"],
                "PFS":vpn_result["pfs"],
                "aggressive_mode":vpn_result["aggrMode"],
                "keying_mode":vpn_result["keyingMode"],
                "NAT_traversal_mode":vpn_result["natTrav"],
                "DH_group_1":vpn_result["dhGrp_1"],
                "DH_group_2":vpn_result["dhGrp_2"],
                "encryption_1":vpn_result["encrpt_1"],
                "encryption_2":vpn_result["encrpt_2"],
                "authentication_1":vpn_result["authen_1"],
                "authentication_2":vpn_result["authen_2"],
                "enable_IPSEC":vpn_result["enable_vpn"]}
            return Response(json.dumps({"status":"found","details":result_dict}), mimetype='application/json')     
                
        else:
                   
            return Response(json.dumps({"status":"No Record Found"}), mimetype='application/json')  
                
     
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)    
    
def network_details():
    fn="ipsec_details"
    try:
        final_dict={}
        ipsec=redis_cli.hgetall("IPSEC_STATUS")
        if ipsec!=None:
            final_dict["ipsec"]=ipsec
        modem=redis_cli.hgetall("MODEM_STATUS")
        if modem!=None:
            final_dict["modem"]=modem
        ppp=redis_cli.hgetall("PPP_STATUS")
        if ppp!=None:
            final_dict["ppp"]=ppp
            
        
        return Response(json.dumps({"status":"found","details":final_dict}), mimetype='application/json')     
        
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)  
    
def status_of_ppp_modem_ipsec():
    fn="status_of_ppp_modem_ipsec"
    try:
        start=datetime.now()
        
        status=[{ 
                "modem_status":redis_cli.hget(name="MODEM_STATUS" ,key="Modem_status"),
                "ipsec_status":redis_cli.hget(name="IPSEC_STATUS" ,key="ipsec_status"),
                "ppp_status":redis_cli.hget(name="PPP_STATUS",key="ppp_status")}]
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps({"status":"found","details":status}), mimetype='application/json')   
       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
# def check_ioa():


def upload_TLS():
    fn="status_of_ppp_modem_ipsec"
    try: 
        # input = json.loads(request.data)
        # print(input)
        json_data = json.loads(request.form.get("jsonData"))
   
        json_data["num_ssl_certificates"]=json_data["num_ssl_files"]    
        json_data.pop("num_ssl_files")
        # print("---input-----",json_data)
        # print("---file input-----",request.files)
           
        os.system('openssl aes-256-cbc -d -k cms -in /www/login_encrypt.txt -out /www/login_temp.txt')
        with open('/www/login_temp.txt', 'r') as file:
            file_data= file.read()
             
          
        os.system('rm -R /www/login_temp.txt')

        pswd= json.loads(file_data)
        
        data={}
        if json_data["tls_passpharse"]!="":
            
            
            redis_cli.hmset(name="IEC104_CFG", mapping=json_data)
                
            if json_data["num_ssl_certificates"] !="0":
            
                    if os.path.isdir(TLS_folder):
                        
                        for filename in os.listdir(TLS_folder):
                            old_file_path = os.path.join(TLS_folder, filename)
                            if os.path.isfile(old_file_path):
                                os.remove(old_file_path)
                                # print(f'Deleted: {old_file_path}')
                    else:
                            os.makedirs(TLS_folder)
                    # print(  "------------------------------>>>>>>>>>>>>>>>>","ssl_ca_file_name" in  request.files)
                            
                    if  "ssl_ca_file_name" in  request.files:
                        file=request.files["ssl_ca_file_name"]
                        if file and file.filename:
                            file_path=os.path.join(TLS_folder,file.filename)
                            file.save(file_path)
                            data["ssl_ca_file_name"]=file.filename
                        else:
                            data["ssl_ca_file_name"]="NA"
                    else:
                        data["ssl_ca_file_name"]="NA"
                    
                    for idx in range(1,int(json_data["num_ssl_certificates"])+1):
                        
                        
                        if "certificate_{}".format(idx) in request.files:
                            file=request.files["certificate_{}".format(idx)]
                            if file and file.filename:
                                # print("-------cer-----",file.filename)
                                file_path=os.path.join(TLS_folder,file.filename)
                                file.save(file_path)
                                data["ssl_cert_file_{}_name".format(idx)]=file.filename
                            else:
                                data["ssl_cert_file_{}_name".format(idx)]="NA"
                        else:
                            # print("not exist cer".format(idx))
                            data["ssl_cert_file_{}_name".format(idx)]="NA"
                            
                            
                        if "private_key_{}".format(idx) in request.files:   
                            file=request.files["private_key_{}".format(idx)]
                            if file and file.filename:
                                # print("true")
                                file_path=os.path.join(TLS_folder,file.filename)
                                # print("--pri--2--added",file_path)
                                file.save(file_path)
                                data["ssl_pk_file_{}_name".format(idx)]=file.filename
                            else :
                                # print("not exist cer".format(idx))
                                data["ssl_pk_file_{}_name".format(idx)]="NA"
                        else:
                            # print("-----private -------------------------------",idx)
                            data["ssl_pk_file_{}_name".format(idx)]="NA"
            if data!={}: 
                # print("--------data-------",data)   
                     
                redis_cli.hmset(name="IEC104_CFG", mapping=data) 
        else:
              return Response(json.dumps({"status":"Password Incorrect!","info":"warning"}), mimetype='application/json',status=200) 
                
        return Response(json.dumps({"status":"success","info":"success"}), mimetype='application/json',status=200)   
        
            
    # except PermissionError as e:
    #     print(f"Permission denied: {e}")
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
    
    
def getlist_TLS():
    fn="getlist_TLS"
    try:
        result=redis_cli.hgetall("IEC104_CFG")
       
        data={}
        for idx in range(1,int(result.get("num_ssl_certificates",0))+1):
            data["ssl_cert_file_{}_name".format(idx)]=result.get("ssl_cert_file_{}_name".format(idx))
            data["ssl_pk_file_{}_name".format(idx)]=result.get("ssl_pk_file_{}_name".format(idx))
            
            
        data["num_ssl_files"]=result.get("num_ssl_certificates")
        data["tls_passpharse"]=result.get("tls_passpharse")
        data["enable_tls_passpharse"]=result.get("enable_tls_passpharse")
        data["enable_tls"]=result.get("enable_tls")
        data["ssl_ca_file_name"]=result.get("ssl_ca_file_name")
            
        if all(value is None for value in data.values()):
            final={
                "status":"Not Configured!",
            }
           
        else:
            final={
                "status":"success",
                "details":data
            }
          
        return Response(json.dumps(final), mimetype='application/json',status=200)   
        
        
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)
        
        
def mod_tcp_summary_status():
    fn="mod_tcp_summary_status"
    try:
                start=datetime.now()
                num_of_devices=redis_cli.hget("MODTCP_CFG","num_modtcp_slaves")
                status=[]
                for dev_id in range(1,int(num_of_devices) +1):                                                                                                                                                                                                                                                                                                                                                       
                    dev_status ,dev_name=redis_cli.hmget("MODTCP_CFG","comn_status_{}".format(dev_id),"dev_name_{}".format(dev_id))
              
                    status_dict={}
                    status_dict["dev_status"]=dev_status
                    status_dict["dev_name"]=dev_name
                    status_dict["dev_id"]=dev_id
                    status.append(status_dict)
                    
                end=datetime.now()
                difference(start,end,fn)
                print(status)
                if status!={}:
                    return Response(json.dumps({"status":"found","details":status}), mimetype='application/json',status=200) 
                else:
                    
                    return Response(json.dumps({"status":"No Records Found!","info":"hash not exist"}), mimetype='application/json',status=200) 
       
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)    
    

def mod_tcp_device_details():
    fn="mod_tcp_device_details"
    try:
        start=datetime.now()
        if redis_cli.exists("MODTCP_CFG"):
            dev_data=redis_cli.hgetall("MODTCP_CFG")
            
            if redis_cli.exists("MODTCP_CFG"):
                num_of_devices=dev_data["num_modtcp_slaves"]
                dev_list=[]
                for dev_id in range(1,int(num_of_devices)+1):
                    device_config = {
                    "dev_id": dev_data.get("dev_id_{}".format(dev_id), "-"),
                    "dev_name": dev_data.get("dev_name_{}".format(dev_id), "-"),
                    "enable_device": dev_data.get("enable_device_{}".format(dev_id), "-"),
                    "loc_name": dev_data.get("loc_name_{}".format(dev_id), "-"),
                    "ip_addr": dev_data.get("ip_addr_{}".format(dev_id), "-"),
                    "port_num": dev_data.get("port_num_{}".format(dev_id), "-"),
                    "slave_id": dev_data.get("slave_id_{}".format(dev_id), "-"),
                    "retries": dev_data.get("retries_{}".format(dev_id), "-"),
                    "resp_timeout": dev_data.get("resp_timeout_{}".format(dev_id), "-"),
                    "poll_faulty_cnt": dev_data.get("poll_faulty_cnt_{}".format(dev_id), "-"),
                    "comn_status": dev_data.get("comn_status_{}".format(dev_id), "-"),
                    "enable_smart_polling": dev_data.get("enable_smart_polling_{}".format(dev_id), "-"),
                    "num_objs": dev_data.get("num_objs_{}".format(dev_id), "-")
                     }
                    dev_list.append(device_config)
                end=datetime.now()
                difference(start,end,fn)
                print("======================dev get===================",dev_list)

                return Response(json.dumps({"status":"found","num_device":num_of_devices,"details":dev_list}), mimetype='application/json',status=200) 

            else:
                return Response(json.dumps({"status":"No Records Found!","info":"hash not exist"}), mimetype='application/json',status=200)      
        else:
            return Response(json.dumps({"status":"No Records Found!","info":"hash not exist"}), mimetype='application/json',status=200)            
                    


    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)  
    

def  mod_tcp_reg_details():
    fn="mod_tcp_reg_details"
    try:
        start=datetime.now()
        input=json.loads(request.data)
        dev_id=input["dev_id"]  
       
        if redis_cli.exists("MODTCP_DEVICE_{}_REG_CFG".format(input["dev_id"])):
            dev_data=redis_cli.hgetall("MODTCP_DEVICE_{}_REG_CFG".format(input["dev_id"]))
            if dev_data!=None and dev_data!={}:
                num_reg=redis_cli.hget("MODTCP_CFG", "num_objs_{}".format(input["dev_id"]))
                print("==========>>>>>>>>>>>",num_reg)
                num_reg = num_reg or 0
                print("==========>>>>>>>>>>>",num_reg)
                reg_list=[]
                for reg_id in range(1,int(num_reg)+1):
                    reg_obj = {
                    "reg_id":reg_id,
                    "name_id": dev_data.get("name_id_{}_{}".format(dev_id, reg_id), "-"),
                    "func_code": dev_data.get("func_code_{}_{}".format(dev_id, reg_id), "-"),
                    "start_addr": dev_data.get("start_addr_{}_{}".format(dev_id, reg_id), "-"),
                    "num_regs": dev_data.get("num_regs_{}_{}".format(dev_id, reg_id), "-"),
                    "data_format": "1",#dev_data.get("data_format_{}_{}".format(dev_id, reg_id), "1"),
                    "rep_mode": dev_data.get("rep_mode_{}_{}".format(dev_id, reg_id), "-"),
                    "tol_per": dev_data.get("tol_per_{}_{}".format(dev_id, reg_id), "-"),
                    "tol_min": dev_data.get("tol_min_{}_{}".format(dev_id, reg_id), "-"),
                    "tol_max": dev_data.get("tol_max_{}_{}".format(dev_id, reg_id), "-"),
                    "scale_fact": dev_data.get("scale_fact_{}_{}".format(dev_id, reg_id), "-"),
                    "map_config":{}
                }
                    
                   
                    data_104=dev_data.get("map_proto_{}_{}".format(dev_id, reg_id), "-")
                    if data_104!="-" and data_104!="0":
                        reg_obj["map_config"]["map104config"]="True"
                        reg_obj["map_config"]["map104_details"]=[]
                           
                        # data={
                        # "class_mask":reg_data.get("class_mask_{}_{}".format(dev_id,reg_id)),
                        # "group_mask":reg_data.get("grp_mask_{}_{}".format(dev_id,reg_id)),
                        # "data_type":reg_data.get("data_type_{}_{}".format(dev_id,reg_id)),
                        # "ioa":reg_data.get("ioa_{}_{}".format(dev_id,reg_id))
                        # }
                       
                    else:
                        reg_obj["map_config"]["map104config"]="False"
                        reg_obj["map_config"]["map104_details"]=[]

                    reg_list.append(reg_obj)
                end=datetime.now()
                difference(start,end,fn)
                print("=======================modtcp reg==============",reg_list)
                return Response(json.dumps({"status":"found","dev_id":dev_id,"num_register":num_reg,"details":reg_list}), mimetype='application/json',status=200)     
            else:
                print("============1===========")
                return Response(json.dumps({"status":"No Records Found!","info":"hash not exist"}), mimetype='application/json',status=200) 
        else:
            print("============2===========")
            return Response(json.dumps({"status":"No Records Found!","info":"hash not exist"}), mimetype='application/json',status=200)    




    except Exception as e:
            logerr("---------------------------------")
            exc_type, exc_obj, exc_tb = sys.exc_info()
            logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
            logerr("---------------------------------")
            return Response(ser_err, mimetype='application/json', status= 400)  

def modtcp_104_details():
    fn="modbus_104_details"
    try:    
        start=datetime.now()
        input=json.loads(request.data)
       

        final_result={
                    "status" :"found",
                    "port_id" : input["port"],
                    "dev_id":input["dev_id"],
                    "reg_id":input["reg_no"],
                    "map_config":{}
                    }
        group_mask=redis_cli.hget("IEC104_MODTCP_MAP_CFG","grp_mask_{}_{}".format(input["dev_id"],input["reg_no"]))
        class_mask=redis_cli.hget("IEC104_MODTCP_MAP_CFG","class_mask_{}_{}".format(input["dev_id"],input["reg_no"]))
        data_type=redis_cli.hget("IEC104_MODTCP_MAP_CFG","data_type_{}_{}".format(input["dev_id"],input["reg_no"]))
        ioa=redis_cli.hget("IEC104_MODTCP_MAP_CFG","ioa_{}_{}".format(input["dev_id"],input["reg_no"]))
        
        map_dict = [{
                "group_mask":group_mask,
                "class_mask":class_mask,
                "data_type": data_type,
                "ioa": ioa,
                        }]
        
        
        final_result["map_config"]["map104config"]="True"
        final_result["map_config"]["map104_details"]=map_dict

        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps(final_result), mimetype='application/json')
    except Exception as e:
                logerr("---------------------------------")
                exc_type, exc_obj, exc_tb = sys.exc_info()
                logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
                logerr("---------------------------------")
                return Response(ser_err, mimetype='application/json', status= 400)  
def save_mod_tcp_devices():
    fn="save_mod_tcp_devices"
    try:

        start=datetime.now()
        input=json.loads(request.data)
        print("=========mod tcp==input==========",input)
        if input["details"]==[] and input["num_device"]=="0":
            redis_cli.hset("MODTCP_CFG","num_modtcp_slaves","0")
            return Response(json.dumps({"status":"success"}), mimetype='application/json',status=200)   
        else:

            redis_cli.hset("MODTCP_CFG","num_modtcp_slaves", input["num_device"])
            for dev_id in range(0, int(input.get("num_device","0"))):
                dev_obj=input["details"][dev_id]  
                dev_id=dev_id+1
                # 
                  
                 
                save_dev_dict= {
                        "dev_id_{}".format(dev_id):dev_id ,#dev_obj["dev_id"],
                        "dev_name_{}".format(dev_id): dev_obj["dev_name"],
                        "enable_device_{}".format(dev_id): dev_obj["enable_device"],
                        "loc_name_{}".format(dev_id): dev_obj["loc_name"],
                        "ip_addr_{}".format(dev_id): dev_obj["ip_addr"],
                        "port_num_{}".format(dev_id): dev_obj["port_num"],
                        "slave_id_{}".format(dev_id): dev_obj["slave_id"],
                        "retries_{}".format(dev_id): dev_obj["retries"],
                        "resp_timeout_{}".format(dev_id): dev_obj["resp_timeout"],
                        "poll_faulty_cnt_{}".format(dev_id): dev_obj["poll_faulty_cnt"],
                        # "comn_status_{}".format(dev_id):dev_obj["comn_status"],
                        # "enable_smart_polling_{}".format(dev_id):dev_obj["enable_smart_polling"],
                        "num_objs_{}".format(dev_id): dev_obj["num_objs"]

                    }
                    # print(save_dev_dict)
                redis_cli.hmset("MODTCP_CFG",save_dev_dict)
                if dev_obj["enable_device"]=="1":
                    if "details" in dev_obj :
                        if dev_obj["details"]!=[]: 
                        
                            for reg_id in range( 1, int( dev_obj["num_objs"])+1):
                                reg_obj=dev_obj["details"][reg_id-1]
                                save_reg_dict = {
                                    "name_id_{}_{}".format(dev_id, reg_id): reg_obj.get("name_id", "-"),
                                    "func_code_{}_{}".format(dev_id, reg_id): reg_obj.get("func_code", "-"),
                                    "start_addr_{}_{}".format(dev_id, reg_id): reg_obj.get("start_addr", "-"),
                                    "num_regs_{}_{}".format(dev_id, reg_id): reg_obj.get("num_regs", "-"),
                                    "data_format_{}_{}".format(dev_id, reg_id): reg_obj.get("data_format", "-"),
                                    "rep_mode_{}_{}".format(dev_id, reg_id): reg_obj.get("rep_mode", "-"),
                                    "tol_per_{}_{}".format(dev_id, reg_id): reg_obj.get("tol_per", "-"),
                                    "tol_min_{}_{}".format(dev_id, reg_id): reg_obj.get("tol_min", "-"),
                                    "tol_max_{}_{}".format(dev_id, reg_id): reg_obj.get("tol_max", "-"),
                                    "scale_fact_{}_{}".format(dev_id, reg_id): reg_obj.get("scale_fact", "-"),
                                    # "map_proto_{}_{}".format(dev_id, reg_id): reg_obj.get("map_proto", "-")
                                }
                                redis_cli.hmset("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),save_reg_dict)
                                # print('successfuly saved {} register '.format(reg_id))
                          
                                data_104=reg_obj["map_config"]
                                print(data_104)
                                
                                if data_104.get("map104config","False")!="False":
                                 
                                    if data_104.get("map104_details",[])!=[]:
                                        print("==================true----1-----------")
                                        redis_cli.hset("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),key="map_proto_{}_{}".format(dev_id, reg_id),value="1")
                                        save_map_dict = {
                                            "class_mask_{}_{}".format(dev_id, reg_id): data_104["map104_details"][0].get("class_mask", "-"),
                                            "grp_mask_{}_{}".format(dev_id, reg_id): data_104["map104_details"][0].get("group_mask", "-"),
                                            "data_type_{}_{}".format(dev_id, reg_id): data_104["map104_details"][0].get("data_type", "-"),
                                            "ioa_{}_{}".format(dev_id, reg_id): data_104["map104_details"][0].get("ioa", "-")
                                        }
                                        redis_cli.hmset("IEC104_MODTCP_MAP_CFG",save_map_dict)
                                    else:
                                        print("==================true----2-----------")
                                        redis_cli.hset("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),key="map_proto_{}_{}".format(dev_id, reg_id),value="1")   
                                else:
                                    print("==================false----1-----------")
                                    redis_cli.hset("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),key="map_proto_{}_{}".format(dev_id, reg_id),value="0")
                                   
                                # else:
                                #     # print("======>>>>>>>>>>>map proto setted as 0")
                                #     redis_cli.hset("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),key="map_proto_{}_{}".format(dev_id, reg_id),value="0")
                    else:
                        redis_cli.hset("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),key= "num_objs_{}".format(dev_id),value="0")
                            #redis_cli.hset("MODBUS_TCP_DEVICES_CFG",key="map_proto_{}_{}".format(dev_id, reg_id),value="0")

                else:
                    # print(" save enble as o {}".format(dev_id))
                   redis_cli.hset("MODTCP_DEVICE_{}_REG_CFG".format(dev_id), "enable_device_{}".format(dev_id),dev_obj["enable_device"]) 
        end=datetime.now()
        difference(start,end,fn)
        return Response(json.dumps({"status":"success"}), mimetype='application/json',status=200)     


    except Exception as e:
            logerr("---------------------------------")
            exc_type, exc_obj, exc_tb = sys.exc_info()
            logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
            logerr("---------------------------------")
            return Response(ser_err, mimetype='application/json', status= 400)     
    
def serial_modtcp_status1():
    fn="serial_modtcp_status"
    try:
            start=datetime.now()
            input=json.loads(request.data)
            dev_id=input["dev_id"]
            # print("===========modtcp serial status=======>>>>>>>>>>>>>",dev_id)
            if dev_id=="0" or dev_id==0:
                dev_id="1"

     
       
            status_det=redis_cli.hgetall("MODTCP_DEV_STATUS")
            dev_det=redis_cli.hgetall("MODTCP_CFG")
            num_of_devices=dev_det["num_modtcp_slaves"]
            # print(dev_det)
            if status_det=={} or status_det==None:
                return "No Records Found"


            main_dict={}
            dev_status = []
            val = {}
            # main_dict["port"] = dev_det.get("port_num_{}".format(dev_id,"-"))
            main_dict["num_dev"] = num_of_devices
            # var=0
            for m_id in range(1, int(num_of_devices)+1):
                meter = {}
                


                # print(m_id)
                
                if dev_det["enable_device_{}".format(m_id)]=="1":
                    # var=var+1
                    meter["dev_name"] = dev_det["dev_name_{}".format(m_id)]
                    meter["dev_id"] = m_id
                    meter["status"] = dev_det.get("comn_status_{}".format(m_id),"0")
                    meter["num_vals"] = dev_det.get("num_objs_{}".format(m_id),"0")
                    mod_vals = []
                    if m_id==int(dev_id) :
                    
                        for reg_id in range(1, int(meter["num_vals"])+ 1):
                            
                            name_id=redis_cli.hget("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),"name_id_{}_{}".format(dev_id,reg_id))
                            func_code=redis_cli.hget("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),"func_code_{}_{}".format(dev_id,reg_id))
                            bin_val=redis_cli.hget("MODTCP_DEV_STATUS","dev_{}_reg_{}_val".format(dev_id,reg_id))
                            num_regs=redis_cli.hget("MODTCP_DEV_STATUS","num_regs_{}_{}".format(dev_id,reg_id))

                            val = {}
                            val["name"] =name_id
                            val["func_type"] =func_code
                                
                            if int( val["func_type"]) in [1, 2]:
                                bin_val= int(bin_val) or '8b'
                                val_list= []
                                for indx in range(1, int(num_regs)+1):
                                    val_list.append(bin_val[0-indx])
                                    val["val"]= val_list
                            else:
                                val["val"] = int(bin_val) or '8b'
                            
                            mod_vals.append(val)
                    
                    meter["reg_val"] = mod_vals
                    dev_status.append(meter)
                        
            if dev_status==[]:
                return "No Records Found"
    
            main_dict["dev_status"] = dev_status
            main_dict["dev_type"]="Modbus"
            main_dict["status"] = "found"
            resp = main_dict
            end=datetime.now()
            difference(start,end,fn)
            return (resp)
        
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)   


def serial_modtcp_status():
    fn="serial_modtcp_status"
    try:
        start=datetime.now()
        input=json.loads(request.data)
        dev_id=input["dev_id"]
        if dev_id=="0" or dev_id==0:
            dev_id="1"
        num_vals=redis_cli.hget("MODTCP_CFG","num_objs_{}".format(dev_id))
        mod_vals = []
        for reg_id in range(1, int(num_vals)+ 1):
            name,func_type,bin_val_,num_objs=redis_cli.hmget("MODTCP_DEVICE_{}_REG_CFG".format(dev_id),"name_id_{}_{}".format(dev_id,reg_id),"func_code_{}_{}".format(dev_id,reg_id),"dev_{}_reg_{}_val".format(dev_id,reg_id),"num_regs_{}_{}".format(dev_id,reg_id))
            val = {}
            val["name"] =name
            val["func_type"] =func_type
            bin_val=format(bin_val_ or 0,'08b')
            if int( val["func_type"]) in [1, 2]:
                # bin_val=format(bin_val_ or 0,'08b')
                print("========binval",bin_val)
                val_list= []
                print(num_objs)
                for indx in range(1, int(num_objs)+1):
                    if bin_val!=[]:
                        val_list.append(bin_val[0-indx])
                        val["val"]= val_list
            else:
                val["val"] = int(bin_val) or '8b'
            
            mod_vals.append(val)
        end=datetime.now()
        difference(start,end,fn)
        return({"status":"found", "details": mod_vals})
  
    except Exception as e:
        logerr("---------------------------------")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
        logerr("---------------------------------")
        return Response(ser_err, mimetype='application/json', status= 400)   
    
def save_ioa_validation():
    fn="save_ioa_validation"
    try:
        json_data = json.loads(request.data)

        print("======save ioa=======",json_data)



        current_dir = os.path.dirname(os.path.abspath(__file__))
        print("current",current_dir)
        config_path = os.path.join( current_dir,"static", "config")
        file_path = os.path.join(config_path, "ioa_validation.json")
        if os.path.exists(file_path):
            os.remove(file_path)
            print("File deleted successfully:", file_path)
        else:
            print("File not found:", file_path)
        if not os.path.exists(config_path):
            os.makedirs(config_path)
        file_path = os.path.join(config_path, "ioa_validation.json")
        with open(file_path, "w") as f:
            json.dump(json_data, f, indent=4)
        print("File created at:", file_path)
        return "success"

    except Exception as e:
            logerr("---------------------------------")
            exc_type, exc_obj, exc_tb = sys.exc_info()
            logerr(' %s Error on line number : %s : %s' % (fn, exc_tb.tb_lineno, e))
            logerr("---------------------------------")
            return Response(ser_err, mimetype='application/json', status= 400)  
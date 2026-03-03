import numpy as np
import math
import matplotlib.pyplot as plt

# =============================================================================
#  Target Wake Time (TWT) AoI & Power Simulator
#
#  • IEEE 802.11ax / Wi-Fi 6 – **Broadcast TWT agreement**
#  • Operation mode                                  (ref. Table I, Section IV)
#      ─ Non-trigger enabled
#      ─ Announced
#      ─ Implicit
#
# =============================================================================

# [Note]    the unit of time is slot time

import csv

def calculate_covariance(x, y):
    if len(x) != len(y):
        raise ValueError("The two lists must have the same length.")
    n = len(x)
    mean_x = np.mean(x)
    mean_y = np.mean(y)
    covariance = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n)) / (n - 1)
    return covariance

def TWT_AOI_simulator(TWT_parameters):
    # Extract parameters
    B = TWT_parameters['B']  # buffer size
    P_size = TWT_parameters['P_size']  # packet size(bits)
    slot_time = TWT_parameters['slot_time']  # time slot duration (ms)
    T_b = TWT_parameters['T_b']  # beacon interval (slot time)
    Lis = TWT_parameters['Lis']  # Listen Interval
    T_SP = TWT_parameters['T_SP']  # duration of SP (slot time)
    R = TWT_parameters['R']  # max throughput during SP (packets per slot)
    simulation_time = (T_b*Lis*20000)  # simulation time (slot time) #30000
    arrival_rate = TWT_parameters['arrival_rate']  # packet arrival rate (packets per slot)
    
    # Power consumption parameters
    P_SP_idle = TWT_parameters['P_SP_idle']  # Power in SP without receiving data
    P_SP_receive = TWT_parameters['P_SP_receive']  # Power in SP while receiving data
    P_SP_transmit = TWT_parameters['P_SP_transmit']  # Power in SP while receiving data
    P_doze = TWT_parameters['P_doze']  # Power in pure Doze state
    P_beacon = TWT_parameters['P_beacon']  # Power in Doze state receiving beacon
    
    # Derived Parameters
    T_Lis = T_b * Lis  # duration of listen interval (slot time)
    T_Doze = T_Lis - T_SP  # duration of doze state (slot time)
    
    # Initialization
    buffer = []  # AP buffer
    aoi = 0  # initial age of information
    aoi_record = []  # record the age of information
    time_record = []  # record the time of each slot
    total_packets = 0  # generated packets
    total_delay = 0  # total delay of packets
    successful_packets = 0  # successfully received packets
    packet_loss = 0  # number of packets lost
    peak_aoi_list = []  # List to store peak AOI values
    update_time_list = []  # List to store the time of each update
    reset_aoi_record=[]
    update_timer = 0  # Timer to keep track of the time since the last update
    total_power_consumption = 0  # Record total power consumption
    slot_time_record = {'SP_idle_slots': 0, 'SP_receive_slots': 0, 'doze_slots': 0, 'beacon_slots': 0, 'SP_transmit_slots': 0}


    # Main Loop

    for t in range(simulation_time):
        update_timer += 1
        # during SP or Doze
        current_time_in_Lis = t % T_Lis

        if (current_time_in_Lis>0)&(current_time_in_Lis < T_SP):
            is_awake = True
            Control_frame_flag = False
        elif(current_time_in_Lis==0):
            #the STA transmits an HE TB PPDU to the AP in the first time slot of the SP.
            Control_frame_flag = True
            is_awake = True
        else:
            is_awake = False
            Control_frame_flag = False

        # generate packets
        arrivals = np.random.poisson(arrival_rate)
        total_packets += arrivals

        # if buffer is not full, store the arrival time of packets else drop the packets

        if(arrivals>0):
            buffer =[]
            buffer.append(t)  # store the arrival time of packets
        
        # transmit packets if AP is awake
        if is_awake & (Control_frame_flag==False):
            if buffer:  # Buffer is not empty, receiving data
                total_power_consumption += P_SP_receive
                slot_time_record['SP_receive_slots'] += 1
            else:  # Buffer is empty, idle in SP
                total_power_consumption += P_SP_idle
                slot_time_record['SP_idle_slots'] += 1
            
            packets_to_send = min(R, len(buffer))
            packet_delays = []  
            for _ in range(packets_to_send):
                packet_arrival_time = buffer.pop(0)
                successful_packets += 1
                # calculate the packet delay
                packet_delay = t - packet_arrival_time
                total_delay += packet_delay
                packet_delays.append(packet_delay)  
            
            # if packets are sent, reset the age of information to the minimum packet delay
            if packet_delays:
                # Record the Peak AOI and AOi before resetting
             
                aoi_record.append(aoi+1)
                peak_aoi_list.append(aoi+1)
                time_record.append(t)

                # reset the age of information to the minimum packet delay
                
                aoi = min(packet_delays)
                reset_aoi_record.append(aoi)
                update_time_list.append(update_timer)
                update_timer = 0
                continue
            else:
                # no packets sent, increase AOI by 1
                aoi += 1 
        else:
            if(Control_frame_flag==True):
                total_power_consumption += P_SP_transmit
                slot_time_record['SP_transmit_slots'] += 1
            elif current_time_in_Lis == T_SP:  # Receiving beacon in doze state
                total_power_consumption += P_beacon
                slot_time_record['beacon_slots'] += 1
            else:  # Pure doze state
                total_power_consumption += P_doze
                slot_time_record['doze_slots'] += 1  
            # not awake, increase AOI by 1
            aoi += 1  

        # record the age of information
        aoi_record.append(aoi)
        time_record.append(t)

    # Calculate Metrics
    #for i in range(1,70):
    #    print(peak_aoi_list[i]," ",end="")       
   
    #print("update_time_list : ",update_time_list[0:240])
    average_peak_aoi = np.mean(peak_aoi_list)
    average_aoi = np.mean(aoi_record)
    average_update_time = np.mean(update_time_list)
    average_update_time_square = np.mean(np.array(update_time_list)**2)
    average_delay = total_delay / successful_packets if successful_packets > 0 else float('inf')
    packet_loss_rate = packet_loss / total_packets if total_packets > 0 else 0
    average_throughput = successful_packets / simulation_time if simulation_time > 0 else 0
    average_power_consumption = total_power_consumption / simulation_time if simulation_time > 0 else 0
  

    
    # Output Results
    if(False):
        # print the probability of each state (doze state, SP idle, SP receive, beacon)
        print("Pr_SP_idle = ",slot_time_record['SP_idle_slots']/simulation_time)
        print("Pr_SP_reveice = ",slot_time_record['SP_receive_slots']/simulation_time)
        print("Pr_doze = ",slot_time_record['doze_slots']/simulation_time)
        print("Pr_beacon = ",slot_time_record['beacon_slots']/simulation_time)

        print("--------------------<result>----------------------")

        print("arrival rate : ",arrival_rate)
        print(f"packet loss rate          : {packet_loss_rate}")
        print("\n")
        print(f"average D                 : {average_delay} slots")
        print(f"average I                 : {average_update_time}")
        print(f"average I_2               : {average_update_time_square}")
        
        print("\n")
    #print(f"average peak AOI      : {average_peak_aoi:.2f} slot times")

    #print(f"average D                 : {average_delay} slots")
    D_min = np.mean(reset_aoi_record)

    #reset_aoi_record.pop(0)
    #update_time_list.pop()
    #covariance = calculate_covariance(update_time_list,reset_aoi_record)
    
    #print("C(D,I)/E[I] : ",covariance/average_update_time)

    if(False):
        print(f"average D_min             : {D_min} slots")
        print(f"Cov(D_min,I)/E[I]         : {Cor_D_min_I} ")
        print("I_2/(2*I)                 : ",I_2_2_I)
        print("\n")
        print(f"average AOI  sim          : {average_aoi:.2f}  slot times")
        print(f"average AOI  MATH v1      : {AOI_math_v1 :.2f}  slot times")
        print(f"AOI  error_1              : {((AOI_math_v1-average_aoi)/average_aoi*100):.2f}  %")
        print(f"average AOI  MATH v2      : {AOI_math_v2 :.2f}  slot times")
        print(f"AOI  error_2              : {((AOI_math_v2-average_aoi)/average_aoi*100):.2f}  %")

        print("\n")

        print(f"average peak AOI      : {average_peak_aoi:.2f} slot times")
        print(f"average peak AOI math : {D_min+average_update_time:.2f} slot times")
        print(f"pAOI error           : {((D_min+average_update_time-average_peak_aoi)/average_peak_aoi*100):.2f}  %")

    #print(f"average AOI               : {average_aoi:.2f}  slot times")
    #print(f"average AOI  MATH orig    : {aoi_ana:.2f}  slot times")
    #print(f"average AOI  MATH min     : {aoi_ana:.2f}  slot times")
    #print(f"average AOI  MATH ana     : {(Q/T_Lis) :.2f}  slot times")
    
    #print(f"AOI  error                : {((aoi_ana-average_aoi)/average_aoi*100):.2f}  %")
    
    
    #print(f"average AOI  MATH new     : {(np.mean(reset_aoi_record)+(average_update_time_square/(2*average_update_time))+covariance/average_update_time) :.2f}  slot times")
    #print(f"AOI  error                : {((Q/T_Lis-average_aoi)/average_aoi*100):.2f}  %")
    
    #print(f"average throughput    : {average_throughput} packets per slot")
    
    
    if(False):
        # Draw the figure
        plt.figure(figsize=(10, 6))
        plt.plot(time_record, aoi_record, label='AOI over time')
        # Add horizontal lines for average AOI and average peak AOI
        plt.axhline(y=average_aoi, color='red', linestyle='--', label=f'Average AOI = {average_aoi:.2f}')
        plt.axhline(y=average_peak_aoi, color='green', linestyle='--', label=f'Average Peak AOI = {average_peak_aoi:.2f}')
        
        plt.xlabel('Slot Time')
        plt.ylabel('AOI')
        plt.title('AOI vs. Time')
        plt.legend()
        plt.grid(True)
        #plt.savefig(f"AOI_{arrival_rate}.png")
        plt.show()

    return average_delay, average_aoi,average_peak_aoi,average_update_time,average_update_time_square,D_min,average_power_consumption

def write_results_to_csv(arrival_rate, average_delay,average_d_min, average_update_time, average_update_time_2, average_aoi, average_peak_aoi,average_power_consumption,LI,SP, csv_filename='results.csv'):
    # Define the header
    header = ['arrival rate','LI','SP', 'E[D]','E[D_min]', 'E[I]', 'E[I_2]','E[I_2]/(2E[I])', 'E[AOI]', 'E[AOI_peak]','E[PC]']
    # Open the CSV file in append mode
    with open(csv_filename, mode='a', newline='') as file:
        writer = csv.writer(file)
        # Write the header if the file is empty
        if file.tell() == 0:
            writer.writerow(header)
            
        # Write the data row with values rounded to two decimal places
        arrival_rate_rounded =arrival_rate
        average_delay_rounded = round(average_delay, 2)
        average_d＿min_rounded = round(average_d_min, 2)
        average_update_time_rounded = round(average_update_time, 2)
        average_update_time_2_rounded = round(average_update_time_2, 2)
        average_I2_2I = average_update_time_2/(2*average_update_time)
        average_I2_2I_rounded = round(average_I2_2I,2)
        average_aoi_rounded = round(average_aoi, 2)
        average_peak_aoi_rounded = round(average_peak_aoi, 2)
        average_power_consumption_rounded = round(average_power_consumption, 2)
        print("")
        print(f"Writing data to CSV : arrival_rate={arrival_rate_rounded:>2.5f}, LI={LI}, SP={SP}, E[D]={average_delay_rounded:>4.2f}, E[D_min]={average_d_min_rounded:>4.2f}, E[I]={average_update_time_rounded:>4.2f}, E[I_2]={average_update_time_2_rounded:>8.2f}, E[I_2]/(2E[I])={average_I2_2I_rounded:>4.2f}, E[AOI]={average_aoi_rounded:>4.2f}, E[AOI_peak]={average_peak_aoi_rounded:>4.2f}, E[PC]={average_power_consumption_rounded:>4.2f}")

        writer.writerow([arrival_rate_rounded,LI,SP, average_delay_rounded,average_d＿min_rounded ,average_update_time_rounded, average_update_time_2_rounded,average_I2_2I_rounded, average_aoi_rounded, average_peak_aoi_rounded,average_power_consumption_rounded])
    
       
# Example Usage
if __name__ == "__main__":



    #arrival_list = [1/1000,1/800,1/500,1/400,3/1000,1/200,7/1000,1/100,1/80,1/50,1/40,35/1000,1/20,1/16,1/10,16/100,1/5,3/10,1/2,7/10,1]
    #arrival rate = packet / slot time.  (1 slot time = 0.5 ms)
    #arrival_list=[0.001,0.0013 ,0.002,0.0035 ,0.005 ,0.007 ,0.01 ,0.015 ,0.02 ,0.028,0.035 ,0.05 ,0.07 ,0.1 ,0.15 ,0.2 ,0.35 ,0.5 ,0.7 ,1]
    arrival_list=[0.01 ,0.015 ,0.02 ,0.028,0.035 ,0.05 ,0.07 ,0.1 ,0.15 ,0.2 ,0.35 ,0.5 ,0.7 ,1]
    
    arrival_list = [x/2 for x in arrival_list]

    Test_1 = False 
    Test_2 = True
    Test_3 = False
    Test_4 = False


    if(Test_1):
        LI_list = [1,2,3]
        SP_List = [30,30,30] 
    if(Test_2):
        LI_list = [2,2,2]
        SP_List = [30,60,90]
        
    if(Test_3):
        #  awake ratio : 20%
        LI_list = [1,2,3]
        SP_List = [20,40,60]

        #  awake ratio : 30%
        #LI_list = [1,2,3]
        #SP_List = [30,60,90]
     
        #  awake ratio : 40%
        #LI_list = [1,2]
        #SP_List = [40,80]

    if(Test_4):
        LI_list = [1 ,1 ,1 ,1 ,1 ,1 ,1 ,1  ,2 ,2 ,2 ,2 ,2 ,2 ,2 ,2  ,3 ,3 ,3 ,3, 3  ,4 ,4 ,4]
        SP_List = [10,15,20,25,30,35,40,45 ,20,30,40,50,60,70,80,90 ,30,45,60,75,90 ,40,60,80]
       
        arrival_list=[0.01]
    
    if(len(LI_list)!=len(SP_List)):
        print("LI_list and SP_List must have the same length")
        exit()
      
    #print("LI_list : ",LI_list)
    #print("SP_List : ",SP_List)

    

    for LI,SP in zip(LI_list,SP_List):
        
        print("")
        print("------------------- < LI : ",LI," SP : ",SP," > -------------------")
       
        for arrival_rate in arrival_list:
            TWT_parameters = {
                'B': 450,  # buffer size
                'P_size': 100 * 8,  # packet size(bits)
                'slot_time': 0.5,  # time slot duration (ms)
                'T_b': int(100 / 0.5),  # beacon interval (slot time)
                'Lis': LI,  # Listen Interval
                'T_SP': int(SP / 0.5),  # duration of SP (slot time)
                'R': int(30 * 0.5),  # max throughput during SP (packets per slot)
                'arrival_rate': arrival_rate,  # packet arrival rate (packets per slot)
                'P_SP_idle': 300,  # Power in SP without receiving data
                'P_SP_receive': 600,  # Power in SP while receiving data
                'P_SP_transmit': 1000,  # Power in SP while transmitting control frame
                'P_doze': 150,  # Power in pure Doze state
                'P_beacon': 600,  # Power in Doze state receiving beacon
            }
            time = 1
            average_delay =0
            average_aoi=0
            average_peak_aoi = 0
            average_update_time = 0
            average_update_time_2 = 0
            average_d_min =0
            average_power_consumption = 0
            for i in range(time):
                delay, aoi , peak_aoi ,update_time,update_time_2,d_min,power_consumption= TWT_AOI_simulator(TWT_parameters)
                average_aoi+=aoi
                average_delay+=delay
                average_update_time+=update_time
                average_update_time_2+=update_time_2
                average_d_min+=d_min
                average_peak_aoi+=peak_aoi
                average_power_consumption+=power_consumption
            average_aoi/=time
            average_delay/=time
            average_peak_aoi /= time
            average_update_time/=time
            average_update_time_2/=time
            average_d_min/=time
            average_power_consumption/=time

            csv_filename = 'AOI_record/results_LI_'+str(LI)+'_SP_'+str(SP)+'_LIFO_sim.csv'
            if(Test_4):
                formatted_rate = str(arrival_rate).replace('.', '_')  # 轉換 0.01 -> 0_01
                csv_filename = f"AOI_record/results_LI_{str(LI)}_arrival_rate_{formatted_rate}_packets_per_ms_LIFO_sim.csv"
            write_results_to_csv(arrival_rate, average_delay,average_d_min, average_update_time, average_update_time_2, average_aoi, average_peak_aoi,average_power_consumption,LI,SP, csv_filename)
            if(False):
                print("")
                print("--------------------<result>----------------------")
                print("arrival rate = ",arrival_rate)
                print("E[Delay] = ",average_delay)
                print("E[I] = ",average_update_time)
                print("E[I_2] = ",average_update_time_2)
                print("E[AOI] = ",average_aoi)
                print("E[AOI_peak] = ",average_peak_aoi)

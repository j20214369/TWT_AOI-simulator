import math
import csv


# system parameters


slot_time = 0.5  # time slot duration (ms)
T_b = int(100/slot_time)  # beacon interval  (slot time)
Lis = 2  # Listen Interval
T_Lis = T_b * Lis  # duration of listen interval（slot time）
T_SP = int(30/slot_time)  #  duration of SP (slot time)
T_Doze = T_Lis - T_SP  # duration of doze state (slot time)

 # Power consumption parameters
P_SP_idle = 300 # Power in SP without receiving data
P_SP_receive = 600  # Power in SP while receiving data
P_doze = 150  # Power in pure Doze state
P_beacon = 600  # Power in Doze state receiving beacon
P_SP_transmit = 1000 # Power in SP while transmitting control frame



# E[AOI] = E[D]+ E[I^2]/(2*E[I])




e = math.e

# E[I] = sigma (i=0 to T_SP-1) E[AOI|T=t]
#where I is updata AOI time interval

# E[I|T=t] = E[(I|updata in this SP)|T=t] * Pr(updata in this SP)+ E[(I|no updata in this SP)|T=t]*Pr(no updata in future SP) 
def next_updata_aoi_time(i):
    if((i%T_Lis)>=(T_Lis-T_SP)):
        return i+1
    else:
        return math.floor(i/T_Lis)*T_Lis + T_Lis-T_SP + 1
        #return math.floor(i/T_Lis)*T_Lis + T_Lis-T_SP + (T_SP-t)
    
def Eepected_value_I_in_Time(t,arrival_rate):
    
    #print("")
    #print("t",t)
    
    Pr_udpata_in_future_SP=e**(-arrival_rate*(T_SP-1-t))
    Pr_updata_in_this_SP = 1-Pr_udpata_in_future_SP
    #print("")
    #print("Pr_updata_in_this_SP    = ",Pr_updata_in_this_SP)
    #print("Pr_udpata_in_future_SP  = ",Pr_udpata_in_future_SP)

    Pr_no_arrival_in_a_slot = e**(-arrival_rate)

    E_I_updata_in_this_SP = 0
    for i in range(1,T_SP-t-1+1):
        E_I_updata_in_this_SP += (i)*Pr_no_arrival_in_a_slot**(i-1)*(1-Pr_no_arrival_in_a_slot)

    #if(t==59):  
    #    print("E[(I|updata in this SP)|T= ",t, "]   ",E_I_updata_in_this_SP)
    time = 50001

    E_I_updata_in_futrue_SP = 0
    for i in range(1,time):
        #E_I_updata_in_futrue_SP+=(Pr_no_arrival_in_a_slot)**(i)*(1-Pr_no_arrival_in_a_slot)*(next_updata_aoi_time(i)+T_SP-t) 
        E_I_updata_in_futrue_SP+=(Pr_no_arrival_in_a_slot)**(T_SP-t-1+i-1)*(1-Pr_no_arrival_in_a_slot)*(next_updata_aoi_time(i-1)+T_SP-1-t) 
    #if(t==59):  
    #    print("E[(I|updata in futrue SP)|T= ",t, "]   ",E_I_updata_in_futrue_SP)
    #E_I_in_t = E_I_updata_in_this_SP*Pr_updata_in_this_SP + E_I_no_updata_in_futrue_SP*Pr_udpata_in_future_SP
    E_I_in_t = E_I_updata_in_this_SP + E_I_updata_in_futrue_SP
    
    #print("E[(I|in this SP)|T=t]   ",E_I_updata_in_this_SP)
    #print("E[(I|in future SP)|T=t] ",E_I_no_updata_in_futrue_SP)
    #print("E[I|T=t]                ",E_I_in_t)

    return E_I_in_t

def Expected_value_I(arrival_rate):
    E_I = 0

    rewight = 0
   
    Pr_no_arrival_in_a_slot = e**(-arrival_rate)

    for i in range(0,T_SP):
        if(i==0):
            rewight_t = 1 - Pr_no_arrival_in_a_slot**(T_Lis-T_SP+1)
        else:
            rewight_t = 1 - Pr_no_arrival_in_a_slot
        rewight += rewight_t

        E_I_in_i = Eepected_value_I_in_Time(i,arrival_rate)
        #print("E[I | UT = ",i,"]",E_I_in_SP)
        #print("rewight_t = ",rewight_t)
        E_I += E_I_in_i*rewight_t
    #print("rewight = ",rewight)
    E_I /= rewight
    
    return E_I


def Eepected_value_I2_in_Time(t,arrival_rate):
        
        #print("")
        #print("t",t)
        Pr_udpata_in_future_SP=e**(-arrival_rate*(T_SP-1-t))
        Pr_updata_in_this_SP = 1-Pr_udpata_in_future_SP
        #print("")
        #print("Pr_updata_in_this_SP    = ",Pr_updata_in_this_SP)
        #print("Pr_udpata_in_future_SP  = ",Pr_udpata_in_future_SP)
        
        Pr_no_arrival_in_a_slot = e**(-arrival_rate)    
    

    
        E_I2_updata_in_this_SP = 0
        for i in range(1,T_SP-t-1+1):
            #E_I2_updata_in_this_SP += ((i+1)**2)*Pr_no_arrival_in_a_slot**(i)*(1-Pr_no_arrival_in_a_slot)
            E_I2_updata_in_this_SP += (i**2)*Pr_no_arrival_in_a_slot**(i-1)*(1-Pr_no_arrival_in_a_slot)
        time = 50001
    
        E_I2_no_updata_in_futrue_SP = 0
        for i in range(1,time):
            E_I2_no_updata_in_futrue_SP+=(Pr_no_arrival_in_a_slot)**(T_SP-t-1+i-1)*(1-Pr_no_arrival_in_a_slot)*(T_SP-1-t+next_updata_aoi_time(i-1))**2

        #E_I2_in_t =E_I2_updata_in_this_SP*Pr_updata_in_this_SP + E_I2_no_updata_in_futrue_SP*Pr_udpata_in_future_SP
        E_I2_in_t =E_I2_updata_in_this_SP + E_I2_no_updata_in_futrue_SP

        #print("E[(I^2|in this SP)|T=t]   ",E_I2_updata_in_this_SP)

        #print("E[(I^2|in future SP)|T=t] ",E_I2_no_updata_in_futrue_SP)

        #print("E[I^2|T=t]                ",E_I2_in_t)
        return E_I2_in_t

def Expected_value_I2(arrival_rate):
    E_I2 = 0

    rewight = 0
   
    Pr_no_arrival_in_a_slot = e**(-arrival_rate)

    for i in range(0,T_SP):
        if(i==0):
            rewight_t = 1 - Pr_no_arrival_in_a_slot**(T_Lis-T_SP+1)
        else:   
            rewight_t = 1 - Pr_no_arrival_in_a_slot
        rewight += rewight_t

        E_I2_in_i = Eepected_value_I2_in_Time(i,arrival_rate)
        #print("E[I^2 | UT = ",i,"]",E_I2_in_i)
        #print("rewight_t = ",rewight_t)
        E_I2 += E_I2_in_i*rewight_t
    
    E_I2 /= rewight
    #print("rewight = ",rewight)
   

    return E_I2

def Eepected_D_min_in_Time(t,arrival_rate):
    
    Pr_no_arrival_in_a_slot = e**(-arrival_rate)


    D_min_in_t=0
    for i in range(1,T_Doze+1):
        sum = 0
        for j in range(1,T_Doze+1):
            sum+=j*(1-Pr_no_arrival_in_a_slot)*(Pr_no_arrival_in_a_slot)**(j-1)

        D_min_in_t += Pr_no_arrival_in_a_slot**(i-1)*(1-Pr_no_arrival_in_a_slot)*sum
        
    return D_min_in_t


def Expected_D_min(arrival_rate):
    E_D_min = 0

    p0 = e**(-arrival_rate)

    rewight = 0
    for t in range(0,T_Doze+1,1):
        
        #print("t      = ",t)
        #print("time   = ",math.floor((T_Doze-t)*arrival_rate))
        #print("delay  = ",T_Doze-t - math.floor((T_Doze-t)*arrival_rate)*(1/arrival_rate))
        #wight = (p0**(T_Doze - t))
        wight = (1-p0)*(p0)**(t)
        #print("wight  = ",wight)
        E_D_min +=  t * wight
        rewight += wight
    
    
    #print("---------------------------------------------------------------")
    E_D_min /= rewight

    rewight = 0
    for i in range(0,T_SP):
        if(i==0):
            rewight_t = 1 - p0**(T_Lis-T_SP+1)
        else:   
            rewight_t = 1 - p0
        rewight += rewight_t

    E_D_min *= ((1 - p0**(T_Lis-T_SP+1))/rewight)
    #E_D_min *= (1/T_Lis)

    return E_D_min


def Expected_Power_Consumption(arrival_rate):

    
    

    Pr_SP_reveice = 0
    Pr_SP_idle = 0

    for i in range(T_SP-1):
        if(i==0):
            Pr_SP_reveice_t = 1 - e**(-arrival_rate*(T_Doze+2))
        else:
            Pr_SP_reveice_t = 1- e**(-arrival_rate)
        Pr_SP_reveice += Pr_SP_reveice_t
    

    Pr_SP_transmit  = 1  
    Pr_SP_idle = (T_SP) - Pr_SP_reveice - Pr_SP_transmit
    
    #print("\n--------------------------------------")
    #print("T_SP             : ", T_SP)
    #print("T_Doze           : ", T_Doze)
    #print("Pr_SP_receeive   : ", Pr_SP_reveice)
    #print("Pr_SP_idle       : ", Pr_SP_idle)
    #print("Pr_SP_transmit   : ", Pr_SP_transmit)

    
    E_PC =  (1/T_Lis) * ((T_Doze-1)*P_doze + 1* P_beacon )  +   (1/T_Lis) * (  Pr_SP_reveice*P_SP_receive + Pr_SP_idle*P_SP_idle + Pr_SP_transmit*P_SP_transmit ) 
    #print("PC               : ",E_PC)
    #print("--------------------------------------\n")
    
    # print the probability of each state (doze state, SP idle, SP receive, beacon)
    #print("Pr_SP_idle = ",(1/T_Lis)* (Pr_SP_idle))
    #print("Pr_SP_reveice = ",(1/T_Lis)* (Pr_SP_reveice))
    #print("Pr_doze = ",(T_Doze-1)/T_Lis)
    #print("Pr_beacon = ",(1/T_Lis))

    return E_PC

# need to modify
def Peak_AOI(arrival_rate):
    return 0
  

def Expected_value_AOI(arrival_rate,delay):
    E_I = Expected_value_I(arrival_rate)
    E_I2 = Expected_value_I2(arrival_rate)
    peak_aoi = Peak_AOI(arrival_rate)
    E_D_min= Expected_D_min(arrival_rate)
    E_Delay = delay

    E_aoi = E_D_min + E_I2/(2*E_I)

    return E_aoi,E_Delay,E_I,E_I2,peak_aoi,E_D_min

def read_results_from_csv(csv_filename='results.csv'):
    a_list =[]
    d_list =[]
    with open(csv_filename, mode='r') as file:
        reader = csv.DictReader(file)
        #print("Reading arrival rate and E[D] from CSV:")
        for row in reader:
            arrival_rate = float(row['arrival rate'])
            average_delay = float(row['E[D]'])
            a_list.append(arrival_rate)
            d_list.append(average_delay)
            #print(f"Reading data to CSV : arrival_rate={arrival_rate:>2.5f}, E[D]={average_delay:>4.2f}")
    return a_list,d_list

def write_results_to_csv(arrival_rate,average_delay,average_d_min, E_I, E_I2, E_aoi, E_aoi_peak,E_PC, csv_filename='results.csv'):
    # Define the header
    header = ['arrival rate','E[D]','E[D_min]', 'E[I]', 'E[I_2]','E[I_2]/(2E[I])' ,'E[AOI]', 'E[AOI_peak]','E[PC]']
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
        average_update_time_rounded = round(E_I, 2)
        average_update_time_2_rounded = round(E_I2, 2)
        average_I2_2I_rounded = round(E_I2/(2*E_I), 2)
        average_aoi_rounded = round(E_aoi, 2)
        average_peak_aoi_rounded = round(E_aoi_peak, 2)
        average_PC_rounded = round(E_PC, 2)
        print("\n")
        print(f"Writing data to CSV : arrival_rate={arrival_rate_rounded:>2.5f}, E[D]={average_delay_rounded:>4.2f}, E[D_min]={average_d_min_rounded:>4.2f}, E[I]={average_update_time_rounded:>4.2f}, E[I_2]={average_update_time_2_rounded:>8.2f}, E[I_2]/(2E[I])={average_I2_2I_rounded:>4.2f}, E[AOI]={average_aoi_rounded:>4.2f}, E[AOI_peak]={average_peak_aoi_rounded:>4.2f}, E[PC]={average_PC_rounded:>4.2f}")
        #print(f"Writing data to CSV : arrival_rate={arrival_rate_rounded}, E[D]={average_delay_rounded},E[D_min]={average_d_min_rounded}, E[I]={average_update_time_rounded}, E[I_2]={average_update_time_2_rounded},E[I_2]/(2E[I])={average_I2_2I_rounded}, E[AOI]={average_aoi_rounded}, E[AOI_peak]={average_peak_aoi_rounded}")
        #print(f"Writing data to CSV : arrival_rate={arrival_rate_rounded}, E[I] math={average_update_time_rounded}, E[I_2] math={average_update_time_2_rounded},E[I_2]/(2E[I]) math={average_I2_2I_rounded}, E[AOI]={average_aoi_rounded}, E[AOI_peak]={average_peak_aoi_rounded}")
        writer.writerow([arrival_rate_rounded,average_delay_rounded,average_d＿min_rounded ,average_update_time_rounded, average_update_time_2_rounded,average_I2_2I_rounded, average_aoi_rounded, average_peak_aoi_rounded,average_PC_rounded])
    
if __name__ == "__main__":
    
    Test_1 = False
    Test_2 = True
    Test_3 = False
    if(Test_1):
        LI_list = [1,2,3]
        SP_List = [30,30,30]
    if(Test_2):
        LI_list = [2,2,2]
        SP_List = [30,60,90]
    if(Test_3):
        LI_list = [1,2,3]
        SP_List = [30,60,90]
     

    for Lis,SP in zip(LI_list,SP_List):
        print("")
        print("------------------- < LI : ",Lis," SP : ",SP," > -------------------")
        
        T_Lis = T_b * Lis               # duration of listen interval（slot time）
        T_SP = int(SP/slot_time)-1      #  duration of SP (slot time)
        T_Doze = T_Lis - T_SP           # duration of doze state (slot time)
        


        #csv_filename = "AOI_record/results_LI_"+str(Lis)+"_LIFO_sim.csv"
        csv_filename = 'AOI_record/results_LI_'+str(Lis)+'_SP_'+str(SP)+'_LIFO_sim.csv'
        csv_filename_math="AOI_record/results_LI_"+str(Lis)+'_SP_'+str(SP)+"_ana.csv"
    
        #arrival rate = packet / slot time.  (1 slot time = 0.5 ms)
        
        arrival_list,delay_list = read_results_from_csv(csv_filename)
        #arrival_list=[0.01 ,0.015 ,0.02 ,0.028,0.035 ,0.05 ,0.07 ,0.1 ,0.15 ,0.2 ,0.35 ,0.5 ,0.7 ,1]
        #arrival_list = [x/2 for x in arrival_list]

        #delay_list=[0 ,0 ,0 , 0, 0 ,0 ,0 ,0 ,0 ,0 ,0 ,0 ,0 ,0]


        for i in range(len(arrival_list)):

            E_aoi ,E_Delay,E_I,E_I2,peak_aoi,E_D_min =  Expected_value_AOI(arrival_list[i],delay_list[i])
            "原先計算Announced operation mode 的 Expected I 與 Ｄ                "
            "是將SP = SP - 1 , 因為 SP 最開始的time slot 只能傳 control frame      "
            "但 power 要另外計算. 所以 SP 、 Doze time slots 先復原,最後再復原       "
     
            T_SP+=1    
            T_Doze -=1
            E_PC = Expected_Power_Consumption(arrival_list[i])
            T_SP -=1
            T_Doze+=1

            write_results_to_csv(arrival_list[i],E_Delay,E_D_min,E_I,E_I2,E_aoi,E_D_min+E_I,E_PC ,csv_filename_math)

            if(False):
                print("")
                print("--------------------<result>----------------------")
                print("arrival rate = ",arrival_list[i])
                print("E[Delay] = ",E_Delay)
                print("E[I] = ",E_I)
                print("E[I^2] = ",E_I2)
                print("E[I_2]/(2E[I]) = ",E_I2/(2*E_I)) 
                print("E[D_min] = ",E_D_min)
            #print("E[AOI] = ",E_aoi)
            #print("E[AOI_new] = ",E_I*1/2+E_Delay)

            #print("E[AOI_ana_minus] = ",E_Delay + 1/(1-e**(-arrival_list[i])) -1/2)
            #print("E[AOI_ana_multi] = ",E_Delay + 1/(1-e**(-arrival_list[i]))*1/2)
            
            #print("E[AOI_peak] = ",E_Delay+E_I)
            #print("Peak_AOI = ",peak_aoi) #currently not used
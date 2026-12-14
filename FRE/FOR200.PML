IDEN JB=1 CD=R GR=-Y                                                            
TITL BL=3 GL=2 CV=1 HS=1 MD=1                                                   
LCAS CA=101 TY=3 TI=/DW/      RF=102 EQ=2                                       
LCAS CA=102 TY=0 TI=/THERMAL/                                                   
CCAS CA=202 C1=101 C2=102 ME=G EQ=A RF=102                                      
*A3.3S appendix (austenitic)                                                    
MATH CD=101 EX=2 TY=4 TX=650 TA=20                                              
MATD TE=20  EH=200 EX=15.3 SM=127 RM=480 R1=190 R2=235 N0=0.1125 C0=1.198       
     CB=2.6713E-24 CN=8.4                                                       
MATD TE=100 EH=193 EX=15.9 SM=127 RM=430 R1=165 R2=196                          
MATD TE=200 EH=185 EX=16.6 SM=123 RM=390 R1=137 R2=159                          
MATD TE=300 EH=176 EX=17.2 SM=102 RM=380 R1=113 R2=135                          
MATD TE=350 EH=172 EX=17.5 SM=89  RM=380 R1=99  R2=126                          
MATD TE=400 EH=168 EX=17.8 SM=87  RM=380 R1=97  R2=120                          
MATD TE=550 EH=155 EX=18.5 SM=77  RM=350 R1=86  R2=106 *N0=0.05 C0=1.198        
            CB=2.6713E-24 CN=8.4 DU=109                                         
*Eurofer                                                                        
*MATH CD=101 EX=2 TY=4 TX=650 TA=20                                             
*MATD TE=20  EH=217 EX=10.3 SM=212 RM=637 R1=504 R2=541 N0=0.074 C0=1.11        
*MATD TE=550 EH=183 EX=12.4 SM=126 RM=340 R1=295 R2=332 N0=0.039 C0=1.1         
*            CB=2.6713E-24 CN=8.4 DU=109                                        
                                                                                
MATL CD=101                                                                     
DESN TE=550                                                                     
OPER CA=102 TE=550 PR=0                                                         
CROS CD=200 OD=219.07 WT=3.76 MA=0 SO=0                                         
ANCH PT=10                                                                      
TANG PT=20 DX=2 SD=50                                                           
TANP DX=0.5                                                                     
BRAD PT=30 RA=0.5 SD=20 *FF=1                                                   
TANP DY=0.5                                                                     
TANG PT=40 DY=2 SD=50                                                           
ANCH PT=40                                                                      
ENDP                                                                            

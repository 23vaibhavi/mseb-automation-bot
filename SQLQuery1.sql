select * from Mseb_Credentials where connection_type='HT'

CREATE TABLE [dbo].[Mseb_Credentials] (
    [id] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    [consumer_number] VARCHAR(50) NOT NULL,
    [username] VARCHAR(50) NULL,
    [password] VARCHAR(50) NULL,
    [connection_type] VARCHAR(2) NOT NULL CHECK ([connection_type] IN ('HT', 'LT')),
    [created_at] DATETIME NULL DEFAULT (GETDATE())
);

insert into Mseb_Credentials(consumer_number,username,password,connection_type) values
('490018589203','YESHSHREEB-48','Ypcpl@123','LT'),('490019009790','YESHSHREED-9','Ypcpl@123','HT'),
('490019046570','YESHSHREEC248','Ypcpl@123','HT'),('176099064250','YESHSHREEBA25','Ypcpl@123','HT'),
('170016649824','YESHSHREEFLAT1','Ypcpl@123','LT'),('186840537907','YESHSHREEF-17','Ypcpl@123','LT'),
('490014656011',' JAGRUTG3','Ypcpl@123','HT'),('176862608292','YESHSHREES74','Ypcpl@123','LT'),
('490019045900',' YESHWANTW68','Ypcpl@123','HT'),('490010872020','YASHAWANT38','Ypcpl@123','LT')



insert into Mseb_Credentials(consumer_number,username,password,connection_type) values
('490019042060','YESHSHREEB42','Ypcpl@123','HT'),('490019043360','YESHSHREEB4','Ypcpl@123','HT'),
('490018589203','YESHSHREEB-48','Ypcpl@123','LT'),('490019009790','YESHSHREED-9','Ypcpl@123','HT'),
('490019046570','YESHSHREEC248','Ypcpl@123','HT'),('176099064250','YESHSHREEBA25','Ypcpl@123','HT'),
('170016649824','YESHSHREEFLAT1','Ypcpl@123','LT'),('186840537907','YESHSHREEF-17','Ypcpl@123','LT'),
('490014656011',' JAGRUTG3','Ypcpl@123','HT'),('176862608292','YESHSHREES74','Ypcpl@123','LT'),
('490019045900',' YESHWANTW68','Ypcpl@123','HT'),('490010872020','YASHAWANT38','Ypcpl@123','LT')


update Mseb_Credentials set connection_type='LT' where id=11
delete from Mseb_Credentials where id=1 and consumer_number='176862608004' 
update Mseb_Credentials set username='YESHWANTW68' where id=13



CREATE TABLE [dbo].[mseb_bill_details](
    [bill_number] INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    [consumer_number] VARCHAR(50) NULL,
    [consumer_name] VARCHAR(255) NULL,
    [consumer_address_line_1] VARCHAR(255) NULL,
    [consumer_address_line_2] VARCHAR(255) NULL,
    [village] VARCHAR(50) NULL,
    [pincode] VARCHAR(10) NULL,
    [email] VARCHAR(200) NULL,
    [mobile_no] VARCHAR(15) NULL,
    [activity] VARCHAR(50) NULL,
    [meter_number] VARCHAR(50) NULL,
    [seasonal] VARCHAR(200) NULL,
    [tarif_code] VARCHAR(50) NULL,
    [tarif_category] VARCHAR(50) NULL,
    [connected_load] VARCHAR(50) NULL,
    [urban_rural_flag] VARCHAR(10) NULL,
    [express_feeder_flag] VARCHAR(10) NULL,
    [contract_demand] VARCHAR(50) NULL,
    [feeder_voltage] VARCHAR(50) NULL,
    [bill_date] DATE NULL,
    [due_date] DATE NULL,
    [amount] VARCHAR(50) NULL,
    [amount_in_words] VARCHAR(200) NULL,
    [date_if_paid_upto] DATE NULL,
    [amount_if_paid_upto] VARCHAR(50) NULL,
    [date_if_paid_after] DATE NULL,
    [amount_if_paid_after] VARCHAR(50) NULL,
    [billed_demand_kva] VARCHAR(50) NULL,
    [billed_pf] VARCHAR(50) NULL,
    [demand_charges] VARCHAR(50) NULL,
    [wheeling_charges] VARCHAR(50) NULL,
    [energy_charges] VARCHAR(50) NULL,
    [tod_tariff_ec] VARCHAR(50) NULL,
    [fac] VARCHAR(50) NULL,
    [electricity_duty] VARCHAR(50) NULL,
    [tax_on_sale] VARCHAR(50) NULL,
    [charges_for_excess_demand] VARCHAR(50) NULL,
    [debit_bill_adjustment] VARCHAR(50) NULL,
    [delayed_payment_charges_rs] VARCHAR(50) NULL,
    [principle_arrears] VARCHAR(50) NULL,
    [interest_arrears] VARCHAR(50) NULL,
    [prompt_payment_discount_before_PPD] VARCHAR(50) NULL,
    [prompt_payment_discount_after_PPD] VARCHAR(50) NULL,
    [incremental_consum_rebate_before_PPD] VARCHAR(50) NULL,
    [incremental_consum_Rebate_After_PPD] VARCHAR(50) NULL,
    [current_KWH] VARCHAR(50) NULL,
    [current_KVAH] VARCHAR(50) NULL,
    [previous_KWH] VARCHAR(50) NULL,
    [previous_KVAH] VARCHAR(50) NULL,
    [difference_KWH] VARCHAR(50) NULL,
    [difference_KVAH] VARCHAR(50) NULL,
    [multiplying_Factor_KWH] VARCHAR(50) NULL,
    [multiplying_factor_KVAH] VARCHAR(50) NULL,
    [consumption_KWH] VARCHAR(50) NULL,
    [consumption_KVAH] VARCHAR(50) NULL,
    [LT_metering_KWH] VARCHAR(50) NULL,
    [LT_metering_KVAH] VARCHAR(50) NULL,
    [adjustment_solar_KWH] VARCHAR(50) NULL,
    [adjustment_solar_KVAH] VARCHAR(50) NULL,
    [assessed_consumption_KWH] VARCHAR(50) NULL,
    [assessed_consumption_KVAH] VARCHAR(50) NULL,
    [total_consumption_KWH] VARCHAR(50) NULL,
    [total_consumption_KVAH] VARCHAR(50) NULL,
    [reg_date_time] DATETIME NOT NULL DEFAULT GETDATE()
) ON [PRIMARY];



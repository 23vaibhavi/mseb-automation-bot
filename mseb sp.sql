ALTER PROCEDURE GetConsumersToProcess
AS
BEGIN
    SELECT mc.consumer_number,mc.username,mc.password,mc.connection_type
    FROM DButilities..Mseb_Credentials mc
    WHERE NOT EXISTS (
        SELECT 1
        FROM DButilities..mseb_bill_details mb
        WHERE mb.consumer_number = mc.consumer_number
        AND CAST(mb.reg_date_time AS DATE) = CAST(GETDATE() AS DATE)
    )
END

#!/bin/bash
# exit codes of GameServer:
#  0 normal shutdown
#  2 reboot attempt
while :; do
        [ ! -d log ] && mkdir log
	[ -f log/java0.log.0 ] && mv log/java0.log.0 "log/`date +%Y-%m-%d_%H-%M-%S`_java.log"
	[ -f log/stdout.log ] && mv log/stdout.log "log/`date +%Y-%m-%d_%H-%M-%S`_stdout.log"
	nice -n -2 java -Dfile.encoding=UTF-8 -Xmx128m -cp ./../libs/*:l2jserver.jar ru.rt.loginserver.L2LoginServer > log/stdout.log 2>&1
        [ $? -ne 2 ] && break
#	/etc/init.d/mysql restart
	sleep 10;
done

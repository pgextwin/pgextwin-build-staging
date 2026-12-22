/* Optional real Windows SDK test. Uses only a temporary TCP connection on 127.0.0.1. */
#include <winsock2.h>
#include <wchar.h>
#include <stdbool.h>
#include <stdio.h>
#include <hiredis/hiredis.h>
#include "redis_socket_idle.h"

static bool readable_within_3s(SOCKET s)
{
	fd_set readfds;
	TIMEVAL left={3,0};
	FD_ZERO(&readfds);
	FD_SET(s,&readfds);
	return select(0,&readfds,NULL,NULL,&left)==1;
}

#define GUARD(condition, label) \
	do { if (!(condition)) { fprintf(stderr,"FAIL REAL WINSOCK %s wsa=%d\n",label,WSAGetLastError()); goto end; } \
	     else { printf("PASS REAL WINSOCK %s\n",label); } } while (0)

int main(void)
{
	WSADATA wsa;
	if (WSAStartup(MAKEWORD(2,2),&wsa)) return 2;
	SOCKET listener=INVALID_SOCKET, client=INVALID_SOCKET, peer=INVALID_SOCKET;
	int result=1, addrlen=sizeof(struct sockaddr_in);
	struct sockaddr_in addr={0};
	char data='\0';
	addr.sin_family=AF_INET;
	addr.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
	GUARD(sizeof(redisFD)==sizeof(SOCKET) && !redis_fdw_socket_idle(REDIS_INVALID_FD),"64-bit invalid handle");
	listener=socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
	GUARD(listener!=INVALID_SOCKET && bind(listener,(struct sockaddr *)&addr, sizeof(addr))==0 &&
		  listen(listener,1)==0 && getsockname(listener,(struct sockaddr *)&addr,&addrlen)==0,"ephemeral loopback listener");
	client=socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
	GUARD(client!=INVALID_SOCKET && connect(client,(struct sockaddr *)&addr,sizeof(addr))==0,"local TCP client");
	peer=accept(listener,NULL,NULL);
	GUARD(peer!=INVALID_SOCKET && redis_fdw_socket_idle((redisFD)client),"reuses idle socket");
	GUARD(send(peer,"R",1,0)==1 && readable_within_3s(client) && !redis_fdw_socket_idle((redisFD)client),"pending data makes socket unfit");
	GUARD(recv(client,&data,1,0)==1 && data=='R' && redis_fdw_socket_idle((redisFD)client),"probe leaves data unread and reuses drained socket");
	GUARD(shutdown(peer,SD_SEND)==0 && readable_within_3s(client) && !redis_fdw_socket_idle((redisFD)client),"peer orderly shutdown");
	result=0;
end:
	if (peer!=INVALID_SOCKET) closesocket(peer);
	if (client!=INVALID_SOCKET) closesocket(client);
	if (listener!=INVALID_SOCKET) closesocket(listener);
	WSACleanup();
	return result;
}


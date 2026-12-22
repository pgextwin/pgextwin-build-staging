#include "postgres.h"
#include "miscadmin.h"
#include "storage/pmsignal.h"
__declspec(dllexport) int w20_probe(void) {
    return (PostmasterIsAliveInternal() ? 1 : 0)
         + (QueryCancelPending ? 2 : 0)
         + (ProcDiePending ? 4 : 0);
}

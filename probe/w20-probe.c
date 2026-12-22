#include <stdbool.h>
#include <signal.h>
bool PostmasterIsAliveInternal(void);
extern volatile sig_atomic_t QueryCancelPending;
extern volatile sig_atomic_t ProcDiePending;
__declspec(dllexport) int w20_probe(void) {
    return (PostmasterIsAliveInternal() ? 1 : 0)
         + (QueryCancelPending ? 2 : 0)
         + (ProcDiePending ? 4 : 0);
}

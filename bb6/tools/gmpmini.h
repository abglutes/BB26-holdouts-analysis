// minimal GMP declarations (the container has libgmp.so.10 but no gmp.h)
#ifndef GMPMINI_H
#define GMPMINI_H
#include <stddef.h>
typedef unsigned long mp_limb_t;
typedef struct { int _mp_alloc; int _mp_size; mp_limb_t* _mp_d; } __mpz_struct;
typedef __mpz_struct mpz_t[1]; typedef __mpz_struct* mpz_ptr; typedef const __mpz_struct* mpz_srcptr;
#define G(n) __gmpz_##n
void G(init)(mpz_ptr); void G(clear)(mpz_ptr); void G(set)(mpz_ptr, mpz_srcptr); void G(set_si)(mpz_ptr, long); void G(set_ui)(mpz_ptr, unsigned long);
void G(add)(mpz_ptr, mpz_srcptr, mpz_srcptr); void G(sub)(mpz_ptr, mpz_srcptr, mpz_srcptr); void G(mul)(mpz_ptr, mpz_srcptr, mpz_srcptr);
void G(add_ui)(mpz_ptr, mpz_srcptr, unsigned long); void G(sub_ui)(mpz_ptr, mpz_srcptr, unsigned long); void G(mul_si)(mpz_ptr, mpz_srcptr, long); void G(mul_ui)(mpz_ptr, mpz_srcptr, unsigned long);
void G(fdiv_q)(mpz_ptr, mpz_srcptr, mpz_srcptr); void G(fdiv_r)(mpz_ptr, mpz_srcptr, mpz_srcptr); void G(tdiv_q_ui)(mpz_ptr, mpz_srcptr, unsigned long); void G(divexact)(mpz_ptr, mpz_srcptr, mpz_srcptr);
int G(cmp)(mpz_srcptr, mpz_srcptr); int G(cmp_si)(mpz_srcptr, long); int G(cmp_ui)(mpz_srcptr, unsigned long);
double G(get_d)(mpz_srcptr); long G(get_si)(mpz_srcptr); unsigned long G(get_ui)(mpz_srcptr); char* G(get_str)(char*, int, mpz_srcptr); size_t G(sizeinbase)(mpz_srcptr, int);
void G(neg)(mpz_ptr, mpz_srcptr); void G(abs)(mpz_ptr, mpz_srcptr); int G(fits_slong_p)(mpz_srcptr); void G(mul_2exp)(mpz_ptr, mpz_srcptr, unsigned long); void G(pow_ui)(mpz_ptr, mpz_srcptr, unsigned long);
#define mpz_tdiv_q_ui G(tdiv_q_ui)
#define mpz_init G(init)
#define mpz_clear G(clear)
#define mpz_set G(set)
#define mpz_set_si G(set_si)
#define mpz_set_ui G(set_ui)
#define mpz_add G(add)
#define mpz_sub G(sub)
#define mpz_mul G(mul)
#define mpz_add_ui G(add_ui)
#define mpz_sub_ui G(sub_ui)
#define mpz_mul_si G(mul_si)
#define mpz_mul_ui G(mul_ui)
#define mpz_fdiv_q G(fdiv_q)
#define mpz_fdiv_r G(fdiv_r)
#define mpz_divexact G(divexact)
#define mpz_cmp G(cmp)
#define mpz_cmp_si G(cmp_si)
#define mpz_cmp_ui G(cmp_ui)
#define mpz_get_d G(get_d)
#define mpz_get_si G(get_si)
#define mpz_get_str G(get_str)
#define mpz_sizeinbase G(sizeinbase)
#define mpz_neg G(neg)
#define mpz_fits_slong_p G(fits_slong_p)
#define mpz_mul_2exp G(mul_2exp)
#define mpz_pow_ui G(pow_ui)
#endif

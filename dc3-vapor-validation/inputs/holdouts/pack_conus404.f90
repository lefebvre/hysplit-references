! Pack the regional CONUS404 pressure-level fields using HYSPLIT's ARL library.
program pack_conus404
  use iso_fortran_env, only: int32, real32, iostat_end
  implicit none
  include 'pakset.inc'
  include 'pakrec.inc'
  include 'pakndx.inc'

  interface
     subroutine pakinp(rvar,cvar,nx,ny,nx1,ny1,lx,ly,prec,nexp,var1,ksum)
       real, intent(out) :: rvar(:,:)
       character(1), intent(in) :: cvar(:)
       integer, intent(in) :: nx,ny,nx1,ny1,lx,ly,nexp
       real, intent(in) :: prec,var1
       integer, intent(inout) :: ksum
     end subroutine pakinp
  end interface

  integer, parameter :: unit = 20
  character(4), parameter :: surface(*) = [character(4) :: &
      'SHGT','PRSS','TPP1','PBLH','T02M','U10M','V10M']
  character(4), parameter :: air(*) = [character(4) :: 'HGTS','TEMP','UWND','VWND','WWND','SPHU']
  integer :: nx, ny, nz, nxy, stream, ios, level, k, nexp, ksum
  real :: prec, var1
  common / pakval / prec,nexp,var1,ksum
  integer(int32) :: date(5)
  real(real32), allocatable :: field(:,:), decoded(:,:)
  character(1), allocatable :: bytes(:)
  character(4096) :: config, input, output

  if (command_argument_count() /= 3) error stop 'Usage: pack_conus404 CONFIG STREAM OUTPUT'
  call get_command_argument(1,config)
  call get_command_argument(2,input)
  call get_command_argument(3,output)
  call pakset(unit,config,1,nx,ny,nz)
  nxy = nx*ny
  allocate(field(nx,ny),decoded(nx,ny),bytes(nxy))
  open(newunit=stream,file=input,access='stream',form='unformatted',status='old',action='read')
  open(unit,file=output,access='direct',form='unformatted',recl=nxy+50,status='new')
  do
     read(stream,iostat=ios) date
     if (ios == iostat_end) exit
     if (ios /= 0) error stop 'Invalid date in CONUS404 stream'
     do k=1,size(surface)
        call pack_field(surface(k),1)
     end do
     do level=2,nz
        do k=1,size(air)
           call pack_field(air(k),level)
        end do
     end do
     call pakndx(unit)
  end do
  close(stream)
  close(unit)

contains

  subroutine pack_field(label, ilevel)
    character(4), intent(in) :: label
    integer, intent(in) :: ilevel
    character(4) :: residual

    read(stream) field
    call write_grid(field,label,ilevel)
    select case(label)
    case('TPP1')
       residual = 'DIFR'
    case('WWND')
       residual = 'DIFW'
    case default
       return
    end select
    call pakinp(decoded,bytes,nx,ny,1,1,nx,ny,prec,nexp,var1,ksum)
    call write_grid(field-decoded,residual,ilevel)
  end subroutine pack_field

  subroutine write_grid(values,label,ilevel)
    real(real32), intent(in) :: values(:,:)
    character(4), intent(in) :: label
    integer, intent(in) :: ilevel

    call pakrec(unit,values,bytes,nx,ny,nxy,label,date(1),date(2),date(3),date(4),date(5),0,ilevel,0)
  end subroutine write_grid
end program pack_conus404

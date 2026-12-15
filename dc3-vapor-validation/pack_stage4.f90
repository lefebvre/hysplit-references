! Write one daily precipitation-only file using the HYSPLIT ARL packer.
program pack_stage4
  use iso_fortran_env, only: int32, real32
  implicit none
  include 'pakset.inc'
  include 'pakrec.inc'
  include 'pakndx.inc'

  integer, parameter :: arl_unit = 20
  integer :: nx, ny, levels, cells, stream, status, fields
  integer(int32) :: date(5)
  real(real32), allocatable :: rain(:, :)
  character(1), allocatable :: packed(:)
  character(4096) :: config, input, output

  if (command_argument_count() /= 3) error stop 'Usage: pack_stage4 CONFIG STREAM OUTPUT'
  call get_command_argument(1, config)
  call get_command_argument(2, input)
  call get_command_argument(3, output)

  call pakset(arl_unit, config, 1, nx, ny, levels)
  if (levels /= 1) error stop 'Expected one surface precipitation level'
  cells = nx * ny
  allocate(rain(nx, ny), packed(cells))
  open(newunit=stream, file=input, access='stream', form='unformatted', status='old', action='read')
  open(arl_unit, file=output, access='direct', form='unformatted', recl=cells + 50, status='new')
  fields = 0
  do
    read(stream, iostat=status) date
    if (is_iostat_end(status)) exit
    if (status /= 0) error stop 'Could not read timestamp'
    read(stream, iostat=status) rain
    if (status /= 0) error stop 'Could not read precipitation grid'
    call pakrec(arl_unit, rain, packed, nx, ny, cells, 'TPP1', date(1), date(2), date(3), date(4), date(5), 0, 1, 0)
    call pakndx(arl_unit)
    fields = fields + 1
  end do
  if (fields < 2) error stop 'The external-rain reader needs at least two records to identify the cadence'
  close(stream)
  close(arl_unit)
end program pack_stage4

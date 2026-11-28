import pytest
from services.web_trip_service import _positive,_positive_int
@pytest.mark.parametrize("v",["",None,"abc",float("nan"),-1])
def test_positive_rejects_invalid(v):
 with pytest.raises(ValueError): _positive(v,"Amount")
@pytest.mark.parametrize("v",["2.5","abc",-2,0])
def test_positive_int_rejects_invalid(v):
 with pytest.raises(ValueError): _positive_int(v,"Days")
def test_positive_zero_allowed_when_requested():
 assert _positive("0","Budget",allow_zero=True)==0
 assert _positive_int("0","Nights",allow_zero=True)==0

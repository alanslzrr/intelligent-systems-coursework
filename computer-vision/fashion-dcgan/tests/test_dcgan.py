import torch

from dcgan.fid import for_inception, frechet_distance
from dcgan.models import LATENT, discriminator, generator, parameters
from dcgan.training import Trainer


def test_shapes_range_and_size():
    images = generator()(torch.randn(4, LATENT))
    assert images.shape == (4, 1, 28, 28)
    assert images.abs().max() <= 1
    assert discriminator()(images).shape == (4, 1)
    assert (parameters(generator()), parameters(discriminator())) == (2_305_473, 213_249)


def test_step_updates_both_networks():
    torch.manual_seed(0)
    trainer = Trainer(generator(), discriminator(), torch.device("cpu"))
    before = [p.clone() for n in (trainer.generator, trainer.discriminator) for p in n.parameters()]
    metrics = trainer.step(torch.rand(8, 1, 28, 28) * 2 - 1)
    after = [p for n in (trainer.generator, trainer.discriminator) for p in n.parameters()]
    assert all(torch.isfinite(value) for value in metrics.values())
    assert all(not torch.equal(a, b) for a, b in zip(before, after))


def test_inception_input():
    x = for_inception(torch.tensor([-1.0, 1.0]).view(2, 1, 1, 1).expand(2, 1, 28, 28))
    assert (x.shape, x.dtype) == ((2, 3, 299, 299), torch.uint8)
    assert (x[0].max(), x[1].min()) == (0, 255)


def test_frechet_distance_has_a_known_value():
    identity, zeros = torch.eye(3, dtype=torch.float64), torch.zeros(3, dtype=torch.float64)
    assert abs(frechet_distance(zeros, identity, zeros, identity)) < 1e-9
    # Unit covariance against 4 times the identity, means one apart: 1 + 3 * (1 + 4 - 2 * 2).
    shifted = torch.tensor([1.0, 0, 0], dtype=torch.float64)
    assert abs(frechet_distance(zeros, identity, shifted, 4 * identity) - 4) < 1e-9
